# =============================================================================
# 04_report_design.tcl  -  read-only report of an OrCAD Capture design (.DSN)
# Lists every page (size, title block), every part instance with reference,
# value, PCB Footprint, FUNCTION, MPN and position, off-page connectors and the
# design cache. Never saves.
#
#   cd C:\Cadence\OrCADX_26.1\tools\bin
#   tclsh.exe C:/Cadence/ESE/scripts/04_report_design.tcl [design.DSN]
# Default: the scripted copy (fencinghitdetector_scripted\FENCINGHITDETECTOR.DSN)
# =============================================================================
set DSN [expr {[llength $argv] > 0 ? [lindex $argv 0] : \
    "C:/Cadence/ESE/ORCAD_LABORATORIES/workspace/projects/fencinghitdetector_scripted/FENCINGHITDETECTOR.DSN"}]

if {[info commands DboTclHelper_sCreateSession] eq ""} {
    load orDb_Dll_Tcl64.dll DboTclWriteBasic
}
proc cs {s} { return [DboTclHelper_sMakeCString $s] }
proc str {c} { return [DboTclHelper_sGetConstCharPtr $c] }
proc objname {o} { set c [DboTclHelper_sMakeCString]; $o GetName $c; return [str $c] }
proc prop {o name} {
    set v [DboTclHelper_sMakeCString]
    $o GetEffectivePropStringValue [cs $name] $v
    return [str $v]
}

set s  [DboTclHelper_sCreateSession]
set st [DboState]
set d  [$s GetDesignAndSchematics [cs $DSN] $st]
if {$d eq "NULL"} { puts "ERROR: cannot open $DSN"; exit 1 }
puts "Design: $DSN"
set sch [$d GetRootSchematic $st]
set total 0
set overlaps {}
set offover {}
set outside {}
set empty {}
set pi [$sch NewPagesIter $st]
while {[set p [$pi NextPage $st]] ne "NULL"} {
    set pname [objname $p]
    set z [DboTclHelper_sMakeCString]; $p GetSizeName $z
    set PW [expr {[$p GetPageWidth]/10}]; set PH [expr {[$p GetPageHeight]/10}]
    puts "\n=== page $pname  size [str $z] ([expr {$PW/100.0}] x [expr {$PH/100.0}] in)"
    set tbrects {}
    set partrects {}
    set ti [$p NewTitleBlocksIter $st]
    while {[set t [$ti NextTitleBlock $st]] ne "NULL"} {
        set l [$t GetLocation $st]; set bb [$t GetBoundingBox]
        set tx [DboTclHelper_sGetCPointX $l]; set ty [DboTclHelper_sGetCPointY $l]
        set br [DboTclHelper_sGetCRectBottomRight $bb]
        set tx1 [expr {$tx + [DboTclHelper_sGetCPointX $br]}]; set ty1 [expr {$ty + [DboTclHelper_sGetCPointY $br]}]
        lappend tbrects [list $tx $ty $tx1 $ty1]
        puts [format "    title block: (%.2f,%.2f)-(%.2f,%.2f) in, %.2f in from right / %.2f in from bottom edge" \
            [expr {$tx/100.0}] [expr {$ty/100.0}] [expr {$tx1/100.0}] [expr {$ty1/100.0}] \
            [expr {($PW-$tx1)/100.0}] [expr {($PH-$ty1)/100.0}]]
        puts "      Title='[prop $t Title]' Doc='[prop $t {Doc}]' Rev='[prop $t RevCode]' Sheet [prop $t {Page Number}] of [prop $t {Page Count}] (page object [$p GetPageNumber $st])"
    }
    set n 0
    set ii [$p NewPartInstsIter $st]
    while {[set i [$ii NextPartInst $st]] ne "NULL"} {
        incr n; incr total
        set pl [DboPartInstToDboPlacedInst $i]
        set loc [$i GetLocation $st]
        # body + pin extents of the placed part (rotation 0) vs the title block
        set lx [DboTclHelper_sGetCPointX $loc]; set ly [DboTclHelper_sGetCPointY $loc]
        set lp [$pl GetPart $st]
        if {$lp ne "NULL"} {
            set bb [$lp GetBoundingBox]
            set a [DboTclHelper_sGetCRectTopLeft $bb]; set b [DboTclHelper_sGetCRectBottomRight $bb]
            set xs [list [DboTclHelper_sGetCPointX $a] [DboTclHelper_sGetCPointX $b]]
            set ys [list [DboTclHelper_sGetCPointY $a] [DboTclHelper_sGetCPointY $b]]
            set pni [$lp NewPinsIter $st]
            while {[set pin [$pni NextPin $st]] ne "NULL"} {
                set h [$pin GetHotSpot $st]; lappend xs [DboTclHelper_sGetCPointX $h]; lappend ys [DboTclHelper_sGetCPointY $h]
            }
            set px0 [expr {$lx + [tcl::mathfunc::min {*}$xs]}]; set px1 [expr {$lx + [tcl::mathfunc::max {*}$xs]}]
            set py0 [expr {$ly + [tcl::mathfunc::min {*}$ys]}]; set py1 [expr {$ly + [tcl::mathfunc::max {*}$ys]}]
            foreach r $tbrects {
                lassign $r tx0 ty0 tx1 ty1
                if {$px0 < $tx1 && $px1 > $tx0 && $py0 < $ty1 && $py1 > $ty0} { lappend overlaps "$pname:[prop $i {Part Reference}]" }
            }
            # displayed Reference / Value text (left-justified at its location, ~7 units/char, 10 high)
            set qx0 $px0; set qy0 $py0; set qx1 $px1; set qy1 $py1
            set di [$i NewDisplayPropsIter $st]
            while {[set dp [$di NextProp $st]] ne "NULL"} {
                set dl [$dp GetLocation $st]; set dn [DboTclHelper_sMakeCString]; $dp GetName $dn
                set tx [expr {$lx + [DboTclHelper_sGetCPointX $dl]}]; set ty [expr {$ly + [DboTclHelper_sGetCPointY $dl]}]
                set tw [expr {7 * [string length [prop $i [str $dn]]]}]
                set qx0 [expr {min($qx0,$tx)}]; set qx1 [expr {max($qx1,$tx+$tw)}]
                set qy0 [expr {min($qy0,$ty-10)}]; set qy1 [expr {max($qy1,$ty+2)}]
            }
            lappend partrects [list [prop $i {Part Reference}] $qx0 $qy0 $qx1 $qy1]
            if {$px0 < 20 || $py0 < 20 || $px1 > $PW-20 || $py1 > $PH-20} { lappend outside "$pname:[prop $i {Part Reference}]" }
        }
        set ref [prop $i "Part Reference"]
        set fp  [prop $i "PCB Footprint"]
        foreach k {"PCB Footprint" "Value" "FUNCTION"} { if {[prop $i $k] eq ""} { lappend empty "$ref:$k" } }
        puts [format "    %-6s %-24s val=%-26s fp=%-24s func=%-14s mpn=%s  @(%.1f,%.1f)" \
            $ref [prop $i "Source Part"] [prop $i Value] $fp [prop $i FUNCTION] \
            [prop $i "Manufacturer Part Number"] \
            [expr {[DboTclHelper_sGetCPointX $loc]/100.0}] [expr {[DboTclHelper_sGetCPointY $loc]/100.0}]]
    }
    set oi [$p NewOffPageConnectorsIter $st]
    set offs {}
    while {[set o [$oi NextOffPageConnector $st]] ne "NULL"} {
        set nm [objname $o]; lappend offs $nm
        # symbol box plus the net name, drawn to the left of the symbol (~7 units/char)
        set l [$o GetLocation $st]; set ox [DboTclHelper_sGetCPointX $l]; set oy [DboTclHelper_sGetCPointY $l]
        set bb [$o GetBoundingBox]
        set a [DboTclHelper_sGetCRectTopLeft $bb]; set b [DboTclHelper_sGetCRectBottomRight $bb]
        set ox0 [expr {$ox + min([DboTclHelper_sGetCPointX $a],[DboTclHelper_sGetCPointX $b]) - 7*[string length $nm] - 5}]
        set ox1 [expr {$ox + max([DboTclHelper_sGetCPointX $a],[DboTclHelper_sGetCPointX $b])}]
        set oy0 [expr {$oy + min([DboTclHelper_sGetCPointY $a],[DboTclHelper_sGetCPointY $b]) - 5}]
        set oy1 [expr {$oy + max([DboTclHelper_sGetCPointY $a],[DboTclHelper_sGetCPointY $b]) + 5}]
        foreach r $partrects {
            lassign $r rf x0 y0 x1 y1
            if {$ox0 < $x1 && $ox1 > $x0 && $oy0 < $y1 && $oy1 > $y0} { lappend offover "$pname:$nm/$rf" }
        }
        foreach r $tbrects {
            lassign $r x0 y0 x1 y1
            if {$ox0 < $x1 && $ox1 > $x0 && $oy0 < $y1 && $oy1 > $y0} { lappend offover "$pname:$nm/title block" }
        }
        if {$ox0 < 20 || $oy0 < 20 || $ox1 > $PW-20 || $oy1 > $PH-20} { lappend outside "$pname:$nm" }
    }
    puts "    parts: $n   off-page connectors: [lsort $offs]"
}
puts "\nTOTAL parts: $total"
puts "Parts overlapping a title block: [expr {[llength $overlaps] ? $overlaps : {none}}]"
puts "Off-page connectors overlapping a part or title block: [expr {[llength $offover] ? $offover : {none}}]"
puts "Parts/connectors outside the page border: [expr {[llength $outside] ? $outside : {none}}]"
if {[llength $empty]} { puts "Empty properties: $empty" } else { puts "All parts have PCB Footprint, Value and FUNCTION." }
set ci [$d NewCachesIter $st]
set cache {}
while {[set c [$ci NextCachedObject $st]] ne "NULL"} { lappend cache [objname $c] }
puts "Design cache ([llength $cache]): [lsort $cache]"
DboTclHelper_sDeleteSession $s
