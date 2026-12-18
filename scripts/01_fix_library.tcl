# =============================================================================
# 01_fix_library.tcl  -  Fencing Hit Detector (ESE, Politecnico di Torino)
#
# Builds FENCING_LIB_v2.OLB from FENCING_LIB.OLB. ONLY THE COPY IS MODIFIED.
#   a) adds BAV99, BAT54, TP (test pad) and ANT (antenna feed) symbols
#   b) sets the PCB Footprint of the existing parts to the names we will draw
#   c) renames the Molex 105164-0001 pin NAMES 1..5 -> VBUS, D-, D+, ID, GND
#      (pin NUMBERS stay 1..5)
#
# Run headless (no Capture GUI needed, Capture may stay open):
#   cd C:\Cadence\OrCADX_26.1\tools\bin
#   tclsh.exe C:/Cadence/ESE/scripts/01_fix_library.tcl
#
# Optional arguments: <source.OLB> <destination.OLB>
# Re-running overwrites FENCING_LIB_v2.OLB (never FENCING_LIB.OLB).
# =============================================================================

set SYMDIR "C:/Cadence/ESE/ORCAD_LABORATORIES/workspace/libraries/symbols"
set SRC [expr {[llength $argv] > 0 ? [lindex $argv 0] : "$SYMDIR/FENCING_LIB.OLB"}]
set DST [expr {[llength $argv] > 1 ? [lindex $argv 1] : "$SYMDIR/FENCING_LIB_v2.OLB"}]

if {[file normalize $SRC] eq [file normalize $DST]} {
    puts "ERROR: source and destination are the same file - refusing to run"
    exit 1
}

# --- footprints to set on existing packages (package name -> footprint) ------
set FOOTPRINTS {
    CC2640R2FRHBT  cc2640_rhb32
    INA333AIDRGR   ina333_wson8
    OPA333AIDBVR   sot23-5_dbv
    SOT23-5_DBV    sot23-5_dbv
    MAX1555EZK+T   max1555_tsot5
    2N7002         smsot23123
    BSS84          smsot23123
    105164-0001    molex_1051640001
    EVQ-P7C01P     evq_p7c01p
    LED            led0603
    XTAL-2012      xtal_2012
}
# (SOT23-5_DBV = TPS7A0233DBVR package, XTAL-2012 = SC20S-7PF20PPM package)

# --- Molex pin renames (old name -> new name) ---------------------------------
set MOLEX_PINS {1 VBUS 2 D- 3 D+ 4 ID 5 GND}

# --- new symbols ---------------------------------------------------------------
# each pin: {name number side y type}   side L/R, y in 0.01 in (10 = 0.1 in grid)
# pin types: 0 input, 1 bidir, 2 output, 3 OC, 4 passive, 5 3-state, 6 OE, 7 power
set NEW_PARTS {
    {BAV99 BAV99_SOT23 D smsot23123 60 40 {
        {A1  1 L 20 4}
        {K2  2 R 10 4}
        {COM 3 R 30 4}
    }}
    {BAT54 BAT54_SOT23 D smsot23123 60 40 {
        {A   1 L 20 4}
        {K   3 R 10 4}
        {NC  2 R 30 4}
    }}
    {TP TP_1MM TP tp_1mm 20 20 {
        {1   1 L 10 4}
    }}
    {ANT ANT_AN043 A ant_an043 40 20 {
        {FEED 1 L 10 4}
    }}
}

# =============================================================================
if {[info commands DboTclHelper_sCreateSession] eq ""} {
    load orDb_Dll_Tcl64.dll DboTclWriteBasic
}
proc cs {s} { return [DboTclHelper_sMakeCString $s] }
proc str {c} { return [DboTclHelper_sGetConstCharPtr $c] }
proc objname {o} { set c [DboTclHelper_sMakeCString]; $o GetName $c; return [str $c] }

if {![file exists $SRC]} { puts "ERROR: $SRC not found"; exit 1 }
if {[llength [glob -nocomplain "[file rootname $DST].OLBlck"]] || [llength [glob -nocomplain "[file rootname $DST].OLBLCK"]]} {
    puts "ERROR: [file tail $DST] is open in Capture (lock file present). Close it in Capture first."
    exit 1
}
file copy -force $SRC $DST
puts "copied [file tail $SRC] -> $DST"

set s   [DboTclHelper_sCreateSession]
set st  [DboState]
set lib [$s GetLib [cs $DST] $st]
if {$lib eq "NULL"} { puts "ERROR: cannot open $DST"; exit 1 }

# existing packages / parts
set pkgs [dict create]
set it [$lib NewPackagesIter $st]
while {[set k [$it NextPackage $st]] ne "NULL"} { dict set pkgs [objname $k] $k }
set parts [dict create]
set it [$lib NewPartsIter $st]
while {[set p [$it NextPart $st]] ne "NULL"} { dict set parts [objname $p] $p }

# ---- b) footprints -----------------------------------------------------------
foreach {pk fp} $FOOTPRINTS {
    if {![dict exists $pkgs $pk]} { puts "WARN: package $pk not found"; continue }
    set k [dict get $pkgs $pk]
    set old [DboTclHelper_sMakeCString]; $k GetPCBFootprint $old
    $k SetPCBFootprint [cs $fp]
    $lib SavePackageAll $k
    puts "footprint  $pk: [str $old] -> $fp"
}

# ---- b2) single-part packages must have an EMPTY device designator -------------
# (TPS7A0233DBVR had "U" and SC20S-7PF20PPM had "Y": placed parts would be
#  named U102U / Y302Y instead of U102 / Y302)
dict for {pk k} $pkgs {
    if {[$k GetSize $st] != 1} continue
    set dv [$k GetDevice 0 $st]
    set c [DboTclHelper_sMakeCString]; $dv GetDesignator $c
    if {[str $c] ne ""} {
        $dv SetDesignator [cs ""]
        $lib SavePackageAll $k
        puts "designator $pk: '[str $c]' -> ''"
    }
}

# ---- b3) body outline of the two hand-made symbols ------------------------------
# build_symbols.tcl drew their boxes with the corners swapped ((0,80)-(100,0)),
# which Capture does not show: add a box with top-left / bottom-right corners.
foreach {pn x0 y0 x1 y1} {TPS7A0233DBVR.Normal 0 0 100 80  SC20S-7PF20PPM.Normal 7 2 13 18} {
    if {![dict exists $parts $pn]} continue
    set p [dict get $parts $pn]
    $p NewBox [DboState] [DboTclHelper_sMakeCPoint $x0 $y0] [DboTclHelper_sMakeCPoint $x1 $y1] 0 0
    $lib SavePart $p
    puts "outline    $pn: box ($x0,$y0)-($x1,$y1)"
}

# ---- c) Molex pin names --------------------------------------------------------
if {[dict exists $parts 105164-0001.Normal]} {
    set p [dict get $parts 105164-0001.Normal]
    set pi [$p NewPinsIter $st]
    while {[set pin [$pi NextPin $st]] ne "NULL"} {
        set c [DboTclHelper_sMakeCString]; $pin GetPinName $c
        set n [str $c]
        if {[dict exists $MOLEX_PINS $n]} {
            $pin SetPinName [cs [dict get $MOLEX_PINS $n]]
            puts "molex pin  $n -> [dict get $MOLEX_PINS $n]"
        }
    }
    $lib SavePart $p
} else { puts "WARN: 105164-0001.Normal not found" }

# ---- a) new symbols ------------------------------------------------------------
set font [DboTclHelper_sMakeLOGFONT "Arial" 8 0 0 0 400 0 0 0 0 7 0 1 16]
foreach def $NEW_PARTS {
    lassign $def name pkgname ref fp w h pins
    if {[dict exists $parts "$name.Normal"]} { puts "skip $name (already there)"; continue }
    set pkg [$lib NewPackage [cs $pkgname] [DboState]]
    $pkg SetReferenceTemplate [cs $ref]
    $pkg SetPCBLib [cs ""]
    $pkg SetPCBFootprint [cs $fp]
    set cell [$lib NewCell [cs $name] [DboState]]
    set part [$lib NewPart [cs "$name.Normal"] [DboState]]
    $cell AddPart $part
    $part SetBoundingBox [DboTclHelper_sMakeCRect 0 $h $w 0]
    $part SetReference [cs $ref]
    $part SetPartValue [cs $name]
    $part SetCellPtr $cell
    $part SetPackagePtr $pkg
    $part SetPinNumbersAreVisible 1
    $part SetPinNamesAreRotated 0
    $part SetPinNamesAreVisible 1
    $part NewDisplayProp [DboState] [cs "Part Reference"] [DboTclHelper_sMakeCPoint 0 -10] 0 $font 48
    $part NewDisplayProp [DboState] [cs "Value"] [DboTclHelper_sMakeCPoint 0 [expr {$h + 10}]] 0 $font 48
    $part NewBox [DboState] [DboTclHelper_sMakeCPoint 0 0] [DboTclHelper_sMakeCPoint $w $h] 0 0
    set pos 0
    foreach pd $pins {
        lassign $pd pn num side y ptype
        if {$side eq "L"} { set sx 0; set hx -20 } else { set sx $w; set hx [expr {$w + 20}] }
        set pin [$part NewSymbolPinScalar [DboState] [cs $pn] $ptype \
                    [DboTclHelper_sMakeCPoint $sx $y] [DboTclHelper_sMakeCPoint $hx $y] 1 $pos]
        if {$pin eq "NULL"} { puts "ERROR: pin $pn of $name"; continue }
        $pin SetIsLong 1
        $pin SetIsClock 0; $pin SetIsDot 0
        $pin SetIsLeftPointing 0; $pin SetIsRightPointing 0
        $pin SetIsNetStyle 0; $pin SetIsNoConnect 0; $pin SetIsGlobal 0
        $pin SetIsNumberVisible 1
        incr pos
    }
    set dev [$pkg NewDevice [cs ""] 0 $cell [DboState]]
    set pos 0
    foreach pd $pins {
        $dev NewPinNumber [cs [lindex $pd 1]] [DboTclHelper_sMakeInt $pos]
        incr pos
    }
    $lib SavePackageAll $pkg
    $lib SavePart $part
    puts "added      $name ($pkgname, ref $ref, footprint $fp, [llength $pins] pins)"
}

# ---- d) Reference / Value text in the default font ------------------------------
# SnapEDA parts use Arial 6 pt and the hand-made ones Arial 8: Capture draws
# such small text as black bars when the page is zoomed out.
set nfix 0
set it [$lib NewPartsIter $st]
while {[set p [$it NextPart $st]] ne "NULL"} {
    set di [$p NewDisplayPropsIter $st]
    set changed 0
    while {[set dp [$di NextProp $st]] ne "NULL"} {
        if {![$dp IsFontDefault $st]} { $dp setFontToDefault; set changed 1 }
    }
    if {$changed} { $lib SavePart $p; incr nfix }
}
puts "fonts      $nfix parts set to the default font"

$s MarkAllLibForSave $lib
set rc [catch {$s SaveLib $lib} e]
puts "SaveLib rc=$rc"
DboTclHelper_sDeleteSession $s
puts "done: $DST"
