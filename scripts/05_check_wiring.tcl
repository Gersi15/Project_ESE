# 05_check_wiring.tcl - READ-ONLY wiring check of the Capture design against
# scripts/netlist_intended.csv (ref,pin,net).
#
# Run (Save in Capture first; the design may stay open):
#   cd C:\Cadence\OrCADX_26.1\tools\bin
#   tclsh.exe C:/Cadence/ESE/scripts/05_check_wiring.tcl [path\to\DESIGN.DSN] [path\to\netlist.csv]
#
# The DSN is copied to %TEMP% and the copy is opened, so the original is never
# touched and a Capture lock does not matter. Connectivity is what DBO reports
# for each pin in the SAVED file (wires, net aliases, power symbols, off-page
# connectors; nets are merged design-wide by net name, as in a flat design).
#
# Net NC     = pin must stay unconnected (a no-connect marker is fine)
# Net DELETE = the part should be removed from the design
# 2-pin R / C / L / FL parts may have pins 1 and 2 swapped.

load orDb_Dll_Tcl64.dll DboTclWriteBasic

set HERE    [file dirname [file normalize [info script]]]
set DSN     [expr {[llength $argv] > 0 ? [lindex $argv 0] : "C:/Cadence/ESE/ORCAD_LABORATORIES/workspace/projects/fencinghitdetector_scripted_v4/FENCINGHITDETECTOR.DSN"}]
set CSV     [expr {[llength $argv] > 1 ? [lindex $argv 1] : "$HERE/netlist_intended.csv"}]
set DSN     [file normalize $DSN]
# off-page / global nets whose NAME must also match
set NAMED   {VBUS VBAT 3V3 3V3_ANA GND INA_OUT BATT_SENSE BATT_EN CHG_STAT LED_DRV BUZ_DRV BTN_USER}

proc cs  {s} { return [DboTclHelper_sMakeCString $s] }
proc str {c} { return [DboTclHelper_sGetConstCharPtr $c] }
proc out {s} { global OUT; append OUT "$s\n"; puts $s }
set OUT ""

if {![file exists $DSN]} { puts "ERROR: $DSN not found"; exit 1 }
if {![file exists $CSV]} { puts "ERROR: $CSV not found"; exit 1 }

# ---- intended netlist --------------------------------------------------------
set want [dict create]            ;# ref.pin -> net
set wantrefs [dict create]        ;# ref -> list of pins
set f [open $CSV r]; set lines [split [read $f] "\n"]; close $f
foreach l [lrange $lines 1 end] {
    set l [string trim $l]; if {$l eq "" || [string index $l 0] eq "#"} continue
    lassign [split $l ,] ref pin net
    set ref [string trim $ref]; set pin [string trim $pin]; set net [string trim $net]
    dict set want "$ref.$pin" $net
    dict lappend wantrefs $ref $pin
}

# ---- read-only copy of the design -------------------------------------------
set tmpdir [expr {[info exists env(TEMP)] ? $env(TEMP) : [file dirname $DSN]}]
set COPY [file join $tmpdir "wiring_check_[pid].DSN"]
file copy -force $DSN $COPY

set s  [DboTclHelper_sCreateSession]
set st [DboState]
set d  [$s GetDesignAndSchematics [cs $COPY] $st]
if {$d eq "NULL"} { puts "ERROR: cannot open the design copy"; file delete -force $COPY; exit 1 }
set sch [$d GetRootSchematic $st]

# ---- actual connectivity -----------------------------------------------------
set have    [dict create]   ;# ref.pin -> actual net name ("" = no net)
set nc      [dict create]   ;# ref.pin -> 1 if it has a no-connect marker
set pinname [dict create]   ;# ref.pin -> pin name
set pintype [dict create]   ;# ref.pin -> pin type (7 = power)
set page    [dict create]   ;# ref -> page
set members [dict create]   ;# actual net -> list of ref.pin
set pages {}
set pgi [$sch NewPagesIter $st]
while {[set p [$pgi NextPage $st]] ne "NULL"} {
    set c [DboTclHelper_sMakeCString]; $p GetName $c; set pname [str $c]; lappend pages $pname
    set ii [$p NewPartInstsIter $st]
    while {[set i [$ii NextPartInst $st]] ne "NULL"} {
        set c [DboTclHelper_sMakeCString]; $i GetReference $c; set ref [str $c]
        dict set page $ref $pname
        set pi [$i NewPinsIter $st]
        while {[set pin [$pi NextPin $st]] ne "NULL"} {
            set c [DboTclHelper_sMakeCString]; $pin GetPinNumber $c; set k "$ref.[str $c]"
            set c [DboTclHelper_sMakeCString]; $pin GetPinName $c; dict set pinname $k [str $c]
            dict set pintype $k [$pin GetPinType $st]
            dict set nc $k [$pin GetIsNoConnect $st]
            set n [$pin GetNet $st]
            set nm ""
            if {$n ne "NULL"} {
                set sn [$n GetSchematicNet]
                set c [DboTclHelper_sMakeCString]
                if {$sn ne "NULL"} { $sn GetName $c } else { $n GetNetName $c }
                set nm [str $c]
            }
            dict set have $k $nm
            if {$nm ne ""} { dict lappend members $nm $k }
        }
    }
}
DboTclHelper_sDeleteSession $s
foreach x [list $COPY ${COPY}lck "[file rootname $COPY].DSNlck" "[file rootname $COPY]_0.DBK"] { catch {file delete -force $x} }

# a pin is connected when its actual net holds at least one other pin
proc conn {k} {
    global have members
    if {![dict exists $have $k]} { return "" }
    set nm [dict get $have $k]
    if {$nm eq "" || [llength [dict get $members $nm]] < 2} { return "" }
    return $nm
}

# ---- parts -------------------------------------------------------------------
set missingparts {}; set extraparts {}; set deleteparts {}
dict for {ref pins} $wantrefs {
    if {![dict exists $page $ref]} { lappend missingparts $ref; continue }
    if {[lsearch -exact [lmap p $pins {dict get $want "$ref.$p"}] DELETE] >= 0} { lappend deleteparts "$ref ([dict get $page $ref])" }
}
dict for {ref pg} $page { if {![dict exists $wantrefs $ref]} { lappend extraparts "$ref ($pg)" } }
set badpins {}
dict for {k net} $want {
    set ref [lindex [split $k .] 0]
    if {[dict exists $page $ref] && ![dict exists $have $k]} { lappend badpins $k }
}

# ---- intended nets (after 2-pin swap tolerance) ------------------------------
proc nets_of {} {
    global want have
    set nets [dict create]
    dict for {k net} $want {
        if {$net in {NC DELETE} || ![dict exists $have $k]} continue
        dict lappend nets $net $k
    }
    return $nets
}
# dominant actual net of an intended net, ignoring the pins of one part
proc dominant {net skipref} {
    global NETS
    set cnt [dict create]
    foreach k [dict get $NETS $net] {
        if {[lindex [split $k .] 0] eq $skipref} continue
        set a [conn $k]; if {$a ne ""} { dict incr cnt $a }
    }
    set best ""; set bn 0
    dict for {a n} $cnt { if {$n > $bn} { set best $a; set bn $n } }
    return $best
}
set NETS [nets_of]
set swapped {}
dict for {ref pins} $wantrefs {
    if {![regexp {^(R|C|L|FL)[0-9]+$} $ref] || [lsort $pins] ne {1 2} || ![dict exists $page $ref]} continue
    set A [dict get $want "$ref.1"]; set B [dict get $want "$ref.2"]
    if {$A in {NC DELETE} || $B in {NC DELETE} || $A eq $B} continue
    set a1 [conn "$ref.1"]; set a2 [conn "$ref.2"]
    set dA [dominant $A $ref]; set dB [dominant $B $ref]
    if {$a1 ne "" && $a2 ne "" && $a1 eq $dB && $a2 eq $dA && !($a1 eq $dA && $a2 eq $dB)} {
        dict set want "$ref.1" $B; dict set want "$ref.2" $A; lappend swapped $ref
    }
}
set NETS [nets_of]

# ---- evaluate ------------------------------------------------------------------
set status [dict create]   ;# intended net -> OK / MISSING
set detail [dict create]
set unconnected {}
dict for {net ks} $NETS {
    set groups [dict create]
    foreach k $ks {
        set a [conn $k]
        if {$a eq ""} { lappend unconnected $k; dict lappend groups "(unconnected)" $k } else { dict lappend groups $a $k }
    }
    if {[dict size $groups] == 1 && ![dict exists $groups "(unconnected)"]} {
        dict set status $net OK
    } else {
        dict set status $net MISSING
        set g {}
        dict for {a kk} $groups { lappend g "$a: [join $kk { }]" }
        dict set detail $net [join $g " | "]
    }
}
# shorts: one actual net holding pins of two or more intended nets
set shorts {}
dict for {a ks} $members {
    if {[llength $ks] < 2} continue
    set in [dict create]
    foreach k $ks { if {[dict exists $want $k]} { dict lappend in [dict get $want $k] $k } }
    set real [lsearch -all -inline -not -regexp [dict keys $in] {^(NC|DELETE)$}]
    if {[llength $real] >= 2} {
        set g {}; dict for {n kk} $in { lappend g "$n: [join $kk { }]" }
        lappend shorts [list $a [join $g " | "] $real]
        foreach n $real { dict set status $n SHORT }
    }
}
# NC pins that are connected to something
set ncbad {}
dict for {k net} $want {
    if {$net ne "NC" || ![dict exists $have $k]} continue
    set a [conn $k]; if {$a ne ""} { lappend ncbad "$k on $a ([join [dict get $members $a] { }])" }
}
# names of global / off-page nets
set namewarn {}
foreach net $NAMED {
    if {![dict exists $NETS $net]} continue
    set a [dominant $net ""]
    if {$a ne "" && $a ne $net} { lappend namewarn "$net is named '$a' in the design" }
}
# nets that exist only because a power-type pin is global (named after the pin)
set implicit {}
dict for {a ks} $members {
    foreach k $ks {
        if {[dict get $pintype $k] == 7 && [dict get $pinname $k] eq $a && ![dict exists $NETS $a]} { lappend implicit "$a ($k)"; break }
    }
}

# ---- report ------------------------------------------------------------------
proc pg_of {k} { global page; return [dict get $page [lindex [split $k .] 0]] }
set nOK 0; set nMiss 0; set nShort 0
dict for {n stt} $status { switch $stt { OK {incr nOK} MISSING {incr nMiss} SHORT {incr nShort} } }

out "Wiring check  [clock format [clock seconds] -format {%Y-%m-%d %H:%M}]"
out "Design:   $DSN  (modified [clock format [file mtime $DSN] -format {%Y-%m-%d %H:%M:%S}])"
out "Netlist:  $CSV  ([dict size $want] pins, [dict size $NETS] nets)"
out ""
out "SUMMARY"
out [format "  nets OK %d / %d,  MISSING or split %d,  SHORTED %d" $nOK [dict size $NETS] $nMiss $nShort]
out [format "  unconnected pins %d,  NC pins connected %d" [llength $unconnected] [llength $ncbad]]
out "  missing parts: [expr {[llength $missingparts] ? [join $missingparts { }] : {none}}]"
out "  parts to delete still present: [expr {[llength $deleteparts] ? [join $deleteparts { }] : {none}}]"
out "  extra parts not in the netlist: [expr {[llength $extraparts] ? [join $extraparts { }] : {none}}]"
if {[llength $badpins]} { out "  pins in the netlist but not on the part: [join $badpins { }]" }
if {[llength $swapped]} { out "  2-pin parts accepted with pins 1/2 swapped: [join $swapped { }]" }
out ""
out "PER PAGE                 nets OK  missing  shorts  unconnected  NC-connected"
foreach pg $pages {
    set o 0; set m 0; set sh 0
    dict for {net ks} $NETS {
        if {[lsearch -exact [lmap k $ks {pg_of $k}] $pg] < 0} continue
        switch [dict get $status $net] { OK {incr o} MISSING {incr m} SHORT {incr sh} }
    }
    set u [llength [lsearch -all -inline [lmap k $unconnected {pg_of $k}] $pg]]
    set ncn 0; foreach x $ncbad { if {[pg_of [lindex $x 0]] eq $pg} { incr ncn } }
    out [format "  %-22s %7d  %7d  %6d  %11d  %12d" $pg $o $m $sh $u $ncn]
}
out ""
out "SHORTS (one design net joins several intended nets)"
if {![llength $shorts]} { out "  none" }
foreach x $shorts { lassign $x a g; out "  design net '$a': $g" }
out ""
out "MISSING / SPLIT nets (pins grouped by the design net they are on)"
set any 0
dict for {net stt} $status { if {[dict exists $detail $net]} { set any 1; out "  $net: [dict get $detail $net]" } }
if {!$any} { out "  none" }
out ""
out "NC pins that are connected"
if {![llength $ncbad]} { out "  none" }
foreach x $ncbad { out "  $x" }
out ""
out "Net names (global / off-page nets should keep their name)"
if {![llength $namewarn]} { out "  ok" }
foreach x $namewarn { out "  WARN $x" }
if {[llength $implicit]} {
    out ""
    out "NOTE design nets named after a power pin (power-type pins are global in Capture):"
    out "  [join $implicit {, }]"
    out "  Such a pin joins the net of the same name even without a wire; once it is wired to the"
    out "  intended net the two merge. Check that no two different supplies share such a pin name."
}
out ""
out "Unconnected pins by page"
foreach pg $pages {
    set ks [lsort -dictionary [lmap k $unconnected {expr {[pg_of $k] eq $pg ? $k : [continue]}}]]
    if {[llength $ks]} { out "  $pg ([llength $ks]): [join $ks { }]" }
}

set rep [file join $HERE "wiring_check_[clock format [clock seconds] -format %Y%m%d_%H%M].txt"]
set f [open $rep w]; puts -nonewline $f $OUT; close $f
puts "\nreport written to $rep"
