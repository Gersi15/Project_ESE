# =============================================================================
# 03_place_parts.tcl  -  Fencing Hit Detector (ESE, Politecnico di Torino)
#
# Builds a SCRIPTED COPY of the Capture project and places every part from
# parts.csv (no wires):
#   projects\fencinghitdetector_scripted\fencinghitdetector.opj  (-> FENCING_LIB_v2)
#   projects\fencinghitdetector_scripted\FENCINGHITDETECTOR.DSN
# The original project (projects\fencinghitdetector) is only READ, never written.
#
# Pages 01_POWER, 02_PIEZO_AFE, 03_MCU_BLE, 04_UI_DRIVERS (PAGE1 is removed),
# each with a TitleBlock3 (Title, Doc ESE-36, Rev 1.0, page n of 4).
# Per page: blocks left to right in the CSV order (= signal flow), parts of a
# block stacked in columns, >= 0.5 in between parts, 0.1 in grid; off-page
# connectors (OFFPAGELEFT-R) stacked at the right edge. A4 landscape, A3 if
# the page does not fit.
#
# Run (Capture may stay open; do NOT have the scripted copy open in Capture):
#   cd C:\Cadence\OrCADX_26.1\tools\bin
#   tclsh.exe C:/Cadence/ESE/scripts/03_place_parts.tcl          (first time)
#   tclsh.exe C:/Cadence/ESE/scripts/03_place_parts.tcl -force   (rebuild: the
#        old scripted copy is moved to fencinghitdetector_scripted_<date-time>)
# Then: tclsh.exe C:/Cadence/ESE/scripts/04_report_design.tcl
# =============================================================================

set ROOT    "C:/Cadence/ESE"
set WS      "$ROOT/ORCAD_LABORATORIES/workspace"
set SRCPRJ  "$WS/projects/fencinghitdetector"
set DSTPRJ  "$WS/projects/fencinghitdetector_scripted"
set FORCE 0
for {set i 0} {$i < [llength $argv]} {incr i} {
    switch -- [lindex $argv $i] {
        -force { set FORCE 1 }
        -out   { incr i; set DSTPRJ [lindex $argv $i] }
        default { puts "unknown argument [lindex $argv $i]"; exit 1 }
    }
}
set CSV     "$ROOT/scripts/parts.csv"
set LIBS [dict create \
    FENCING_LIB_v2 "$WS/libraries/symbols/FENCING_LIB_v2.OLB" \
    Discrete       "C:/Cadence/OrCADX_26.1/tools/capture/library/discrete.olb" ]
set CAPSYM  "C:/Cadence/OrCADX_26.1/tools/capture/library/capsym.olb"
# opj reference to the library (junction path, like the original project)
set OPJ_LIB {C:\ORCAD_LABORATORIES\workspace\libraries\symbols\FENCING_LIB_v2.OLB}

set PAGES   {01_POWER 02_PIEZO_AFE 03_MCU_BLE 04_UI_DRIVERS}
set TB_DOC  "ESE-36"
set TB_REV  "1.0"
set TB_TITLE "Electronic Fencing Hit Detector"

# page sizes in 1/1000 in (DBO page units); placement uses 1/100 in
set SIZES {A4 {11690 8270} A3 {16540 11690}}
set MARGIN   60     ;# 0.6 in from the left / top border
set GAP      50     ;# >= 0.5 in between parts
set BLOCKGAP 80     ;# 0.8 in between blocks
set BOTTOM   50     ;# 0.5 in free at the bottom border
set TBW      420    ;# title block (TitleBlock3 = 3.7 x 1.2 in) zone at the lower right
set TBH      150
set OFFCOLW  180    ;# 1.8 in column on the right for off-page connectors (name text runs left of the symbol)

# =============================================================================
if {[info commands DboTclHelper_sCreateSession] eq ""} {
    load orDb_Dll_Tcl64.dll DboTclWriteBasic
}
proc cs {s} { return [DboTclHelper_sMakeCString $s] }
proc str {c} { return [DboTclHelper_sGetConstCharPtr $c] }
proc objname {o} { set c [DboTclHelper_sMakeCString]; $o GetName $c; return [str $c] }
proc snap {v} { return [expr {int(ceil($v / 10.0)) * 10}] }
proc setprop {o k v} { if {$v ne ""} { $o SetEffectivePropStringValue [cs $k] [cs $v] } }
set problems {}
proc problem {msg} { global problems; lappend problems $msg; puts "PROBLEM: $msg" }

# ---- 0. scripted copy of the project ------------------------------------------
if {[file exists $DSTPRJ]} {
    if {[file exists "$DSTPRJ/FENCINGHITDETECTOR.DSNlck"] || [file exists "$DSTPRJ/FENCINGHITDETECTOR.DSNLCK"]} {
        puts "ERROR: $DSTPRJ is open in Capture (lock file present). Close the project in Capture first."
        exit 1
    }
    if {!$FORCE} {
        puts "ERROR: $DSTPRJ already exists. Re-run with -force to rebuild it"
        puts "       (the existing copy is moved aside, not deleted)."
        exit 1
    }
    set bak "${DSTPRJ}_[clock format [clock seconds] -format %Y%m%d-%H%M%S]"
    file rename $DSTPRJ $bak
    puts "old scripted copy moved to $bak"
}
file mkdir $DSTPRJ
set srcdsn [lindex [glob -nocomplain -directory $SRCPRJ -types f *.DSN *.dsn] 0]
set DSN "$DSTPRJ/FENCINGHITDETECTOR.DSN"
file copy $srcdsn $DSN
set f [open "$SRCPRJ/fencinghitdetector.opj" r]; set opj [read $f]; close $f
set opj [string map [list \
    {C:\ORCAD_LABORATORIES\workspace\libraries\symbols\FENCING_LIB.OLB} $OPJ_LIB \
    {.\fencinghitdetector.DSN} {.\FENCINGHITDETECTOR.DSN} \
    {C:\ORCAD_LABORATORIES\WORKSPACE\PROJECTS\FENCINGHITDETECTOR\FENCINGHITDETECTOR.DSN} \
    "C:\\ORCAD_LABORATORIES\\WORKSPACE\\PROJECTS\\[string toupper [file tail $DSTPRJ]]\\FENCINGHITDETECTOR.DSN" \
    ] $opj]
# any remaining reference to the original project folder (GlobalState view paths)
regsub -all -nocase {(\\projects\\)fencinghitdetector(\\)} $opj "\\1[file tail $DSTPRJ]\\2" opj
set f [open "$DSTPRJ/fencinghitdetector.opj" w]; puts -nonewline $f $opj; close $f
puts "project copy: $DSTPRJ"

# ---- 1. read parts.csv -----------------------------------------------------------
set f [open $CSV r]; fconfigure $f -encoding utf-8; set lines [split [read $f] "\n"]; close $f
set rows {}
set offpage [dict create]
foreach line [lrange $lines 1 end] {
    set line [string trim $line]
    if {$line eq ""} continue
    set c [split $line ","]
    if {[lindex $c 0] eq "OFFPAGE"} { dict set offpage [lindex $c 1] [lindex $c 2]; continue }
    lassign $c page block ref func lib part value fp mfr mpn x y
    lappend rows [dict create page $page block $block ref $ref func $func lib $lib \
        part $part value $value fp $fp mfr $mfr mpn $mpn x $x y $y]
}
puts "parts.csv: [llength $rows] parts"

# ---- 2. open design and libraries ------------------------------------------------
set s  [DboTclHelper_sCreateSession]
set st [DboState]
set d  [$s GetDesignAndSchematics [cs $DSN] $st]
if {$d eq "NULL"} { puts "ERROR: cannot open $DSN"; exit 1 }
set sch [$d GetRootSchematic $st]

set libobj [dict create]
dict for {k path} $LIBS {
    set l [$s GetLib [cs $path] $st]
    if {$l eq "NULL"} { puts "ERROR: cannot open library $path"; exit 1 }
    dict set libobj $k $l
}
set capsym [$s GetLib [cs $CAPSYM] $st]
set offsym [$capsym GetSymbol [cs OFFPAGELEFT-R] $st]
regsub {_p_DboSymbol$} $offsym {_p_DboOffPageSymbol} offsym
set tbsym [DboSymbolToDboTitleBlockSymbol [$capsym GetSymbol [cs TitleBlock3] $st]]

# lib part lookup + extents (relative to the instance origin, 1/100 in)
set partcache [dict create]
proc libpart {lib name} {
    global libobj st partcache
    set key "$lib/$name"
    if {[dict exists $partcache $key]} { return [dict get $partcache $key] }
    set it [[dict get $libobj $lib] NewPartsIter $st]
    set found NULL
    while {[set p [$it NextPart $st]] ne "NULL"} {
        if {[objname $p] eq "$name.Normal"} { set found $p; break }
    }
    if {$found eq "NULL"} { dict set partcache $key {}; return {} }
    # extents from body bounding box + pin hot spots
    set bb [$found GetBoundingBox]
    set tl [DboTclHelper_sGetCRectTopLeft $bb]; set br [DboTclHelper_sGetCRectBottomRight $bb]
    set xs [list [DboTclHelper_sGetCPointX $tl] [DboTclHelper_sGetCPointX $br]]
    set ys [list [DboTclHelper_sGetCPointY $tl] [DboTclHelper_sGetCPointY $br]]
    set pi [$found NewPinsIter $st]
    while {[set pin [$pi NextPin $st]] ne "NULL"} {
        set h [$pin GetHotSpot $st]
        lappend xs [DboTclHelper_sGetCPointX $h]; lappend ys [DboTclHelper_sGetCPointY $h]
    }
    set ext [list [tcl::mathfunc::min {*}$xs] [tcl::mathfunc::max {*}$xs] \
                  [tcl::mathfunc::min {*}$ys] [tcl::mathfunc::max {*}$ys]]
    set r [list $found $ext]
    dict set partcache $key $r
    return $r
}

# ---- 3. layout ---------------------------------------------------------------------
# returns {pageSizeName placements blockinfo}; placement = {rowdict x y}
proc layout {pagerows W H} {
    global MARGIN GAP BLOCKGAP BOTTOM OFFCOLW TBW TBH
    # columns that reach into the title-block zone stop above it
    proc ::colymax {colx W H} {
        global BOTTOM TBW TBH
        if {$colx + 200 > $W - $TBW} { return [expr {$H - $TBH - $BOTTOM}] }
        return [expr {$H - $BOTTOM}]
    }
    set x $MARGIN
    set out {}
    set blocks {}
    set curblock ""
    set colx $x; set colw 0; set y $MARGIN
    set bstart $x
    foreach r $pagerows {
        set lp [libpart [dict get $r lib] [dict get $r part]]
        if {$lp eq {}} continue
        lassign [lindex $lp 1] ex0 ex1 ey0 ey1
        # room for reference (above) and value text (below / beside)
        set txtw [expr {[string length [dict get $r value]] * 5}]
        set w [expr {max($ex1 - $ex0, $txtw) }]
        set h [expr {$ey1 - $ey0 + 30}]
        if {[dict get $r block] ne $curblock} {
            if {$curblock ne ""} {
                lappend blocks [list $curblock $bstart [expr {$colx + $colw}]]
                set colx [expr {$colx + $colw + $BLOCKGAP}]
            }
            set curblock [dict get $r block]
            set bstart $colx; set colw 0; set y $MARGIN
        }
        if {$y + $h > [colymax $colx $W $H] && $y > $MARGIN} {
            set colx [expr {$colx + $colw + $GAP}]; set colw 0; set y $MARGIN
        }
        set ox [snap [expr {$colx - $ex0}]]
        set oy [snap [expr {$y + 15 - $ey0}]]
        if {[dict get $r x] ne ""} { set ox [snap [expr {[dict get $r x]*100}]] }
        if {[dict get $r y] ne ""} { set oy [snap [expr {[dict get $r y]*100}]] }
        lappend out [list $r $ox $oy]
        set colw [expr {max($colw, $w)}]
        set y [expr {$y + $h + $GAP}]
    }
    if {$curblock ne ""} { lappend blocks [list $curblock $bstart [expr {$colx + $colw}]] }
    set right [expr {$colx + $colw}]
    set fits [expr {$right <= $W - $OFFCOLW}]
    return [list $fits $out $blocks $right]
}

# ---- 4. pages ------------------------------------------------------------------------
set page1 [$sch GetPage [cs PAGE1] $st]
set org [dict create]
if {$page1 ne "NULL"} {
    set ti [$page1 NewTitleBlocksIter $st]
    if {[set t [$ti NextTitleBlock $st]] ne "NULL"} {
        foreach k {OrgName OrgAddr1 OrgAddr2 OrgAddr3 OrgAddr4} {
            set v [DboTclHelper_sMakeCString]; $t GetEffectivePropStringValue [cs $k] $v
            dict set org $k [str $v]
        }
    }
}

set n 0
set summary {}
foreach pname $PAGES {
    incr n
    set pagerows [lsearch -all -inline -index 1 [lmap r $rows {list $r [dict get $r page]}] $pname]
    set pagerows [lmap pr $pagerows {lindex $pr 0}]
    # choose A4, else A3
    foreach {sz wh} $SIZES {
        lassign $wh PW PH
        lassign [layout $pagerows [expr {$PW/10}] [expr {$PH/10}]] fits placed blocks right
        puts "  try $pname $sz: right edge [expr {$right/100.0}] in, limit [expr {($PW/10 - $OFFCOLW)/100.0}] in"
        if {$fits} break
    }
    if {!$fits} { problem "$pname does not fit even on A3 (right edge [expr {$right/100.0}] in)" }
    # unique temporary number (PAGE1 still holds 1); renumbered 1..4 after PAGE1 is removed
    set p [$sch NewPage $st [cs $pname] [expr {$n + 1}]]
    if {$p eq "NULL"} { problem "cannot create page $pname"; continue }
    $p SetSizeName [cs $sz]
    $p SetPageSizeInfo $PW $PH 100 0
    # title block
    set tb [$p NewTitleBlock $st $tbsym [cs "TB_$pname"]]
    if {$tb ne "NULL"} {
        # TitleBlock3 is 3.70 x 1.20 in with its origin at the top-left; Capture
        # draws the page border 0.2 in inside the sheet (same as the original
        # PAGE1: A-size 9.7 x 7.2 in -> title block at 5.80, 5.80)
        set TBX [expr {$PW/10 - 20 - 370}]
        set TBY [expr {$PH/10 - 20 - 120}]
        $tb SetLocation [DboTclHelper_sMakeCPoint $TBX $TBY]
        $tb SetKeepInLowerRightCorner 1
        setprop $tb Title "$TB_TITLE - $pname"
        setprop $tb Doc $TB_DOC
        setprop $tb RevCode $TB_REV
        dict for {k v} $org { setprop $tb $k $v }
        # "Schematic Page Number/Count" fields
        $tb SetPageNumber $n
        $tb SetPageCount [llength $PAGES]
        # "Sheet n of m" in the title block shows the title block's own
        # Page Number / Page Count properties (default 1 / 1)
        setprop $tb "Page Number" $n
        setprop $tb "Page Count" [llength $PAGES]
    } else { problem "no title block on $pname" }
    # parts
    set np 0
    foreach pl $placed {
        lassign $pl r ox oy
        set lib [dict get $r lib]
        lassign [libpart $lib [dict get $r part]] lp ext
        set pkg [$lp GetPackagePtr]
        set dev [$pkg GetDevice 0 $st]
        set inst [$p NewPlacedInst $st [cs [dict get $LIBS $lib]] [cs [objname $pkg]] \
                     $lp $dev [DboTclHelper_sMakeCPoint $ox $oy] 0 0 0 0]
        if {$inst eq "NULL"} { problem "cannot place [dict get $r ref]"; continue }
        $inst SetReference [cs [dict get $r ref]]
        setprop $inst Value [dict get $r value]
        if {[dict get $r fp] ne ""} { setprop $inst "PCB Footprint" [dict get $r fp] }
        setprop $inst FUNCTION [dict get $r func]
        setprop $inst Manufacturer [dict get $r mfr]
        setprop $inst "Manufacturer Part Number" [dict get $r mpn]
        # SnapEDA / hand-made symbols carry 6-8 pt fonts that Capture draws as
        # black bars when zoomed out: use the design default font (as Discrete parts)
        set di [$inst NewDisplayPropsIter $st]
        while {[set dp [$di NextProp $st]] ne "NULL"} { $dp setFontToDefault }
        incr np
    }
    foreach r $pagerows {
        if {[libpart [dict get $r lib] [dict get $r part]] eq {}} {
            problem "part [dict get $r part] not found in [dict get $r lib] ([dict get $r ref])"
        }
    }
    # off-page connectors at the right edge
    set ox [snap [expr {$PW/10 - 60}]]
    set oy $MARGIN
    set no 0
    if {[dict exists $offpage $pname]} {
        foreach net [dict get $offpage $pname] {
            set o [$p NewOffPageConnector $st [cs $net] $offsym [DboTclHelper_sMakeCPoint $ox $oy] 0 0 0]
            if {$o eq "NULL"} { problem "off-page $net on $pname" } else { incr no }
            incr oy 50
        }
    }
    $sch SavePage $p 0
    set bl [lmap b $blocks {format "%s %.1f-%.1f in" {*}[list [lindex $b 0] [expr {[lindex $b 1]/100.0}] [expr {[lindex $b 2]/100.0}]]}]
    lappend summary "$pname ($sz): $np parts, $no off-page | [join $bl {; }]"
    puts "page $pname: $sz, $np parts, $no off-page connectors"
}

# ---- 5. remove PAGE1 and save -----------------------------------------------------------
if {$page1 ne "NULL"} {
    $sch DeletePage $page1
}
# page numbers 1..4 (Capture: Schematic Page Properties > Page Number)
set n 0
foreach pname $PAGES {
    incr n
    set p [$sch GetPage [cs $pname] $st]
    if {$p eq "NULL"} continue
    set r [$p SetEffectivePropStringValue [cs "Page Number"] [cs $n]]

    if {[$r Code] != 0} { problem "page number $n on $pname: code [$r Code]" }
    $sch SavePage $p 0
}
set r [$s SaveDesign $d]
puts "SaveDesign code=[$r Code]"
DboTclHelper_sDeleteSession $s

puts "\nSUMMARY"
foreach l $summary { puts "  $l" }
if {[llength $problems]} { puts "PROBLEMS:"; foreach p $problems { puts "  $p" } } else { puts "no problems" }
puts "done: $DSN"
