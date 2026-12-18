# Crea in FENCING_LIB.OLB i due simboli mancanti: TPS7A0233DBVR (SOT-23-5) e SC20S-7PF20PPM (cristallo 2012).
# Ricetta basata sul codice Cadence MdlANDSymbolCreate.tcl (capPSpiceModelApp).
# Uso: python _tools\capture_client.py --file _tools\tcl\build_symbols.tcl

proc fence_build_symbols {} {
    set lSession $::DboSession_s_pDboSession
    DboSession -this $lSession
    set str DboTclHelper_sMakeCString
    set out {}

    set flib [$lSession GetOpenLib [$str "C:/ORCAD_LABORATORIES/workspace/libraries/symbols/FENCING_LIB.OLB"] [DboState]]
    if {$flib eq "NULL"} { return "ERR: FENCING_LIB non aperta" }

    # ---------- pulizia completa della libreria (in memoria) ----------
    set st [DboState]
    set pl {}
    set it [$flib NewPartsIter $st]
    while {1} { set p [$it NextPart $st]; if {$p eq "NULL"} break; lappend pl $p }
    foreach p $pl { $flib DeletePart $p }
    set kl {}
    set it2 [$flib NewPackagesIter $st]
    while {1} { set k [$it2 NextPackage $st]; if {$k eq "NULL"} break; lappend kl $k }
    foreach k $kl { $flib DeletePackageAll $k }
    lappend out "pulizia: -[llength $pl] part, -[llength $kl] package"

    set font [DboTclHelper_sMakeLOGFONT "Arial" 8 0 0 0 400 0 0 0 0 7 0 1 16]

    # ================= TPS7A0233DBVR =================
    set pname "TPS7A0233DBVR"
    set pkg [$flib NewPackage [$str "SOT23-5_DBV"] [DboState]]
    $pkg SetReferenceTemplate [$str "U"]
    $pkg SetPCBLib [$str ""]
    $pkg SetPCBFootprint [$str "sot23-5_dbv"]
    set cell [$flib NewCell [$str $pname] [DboState]]
    set part [$flib NewPart [$str "$pname.Normal"] [DboState]]
    $cell AddPart $part
    $part SetBoundingBox [DboTclHelper_sMakeCRect 0 80 100 0]
    $part SetReference [$str "U"]
    $part SetPartValue [$str $pname]
    $part SetCellPtr $cell
    $part SetPackagePtr $pkg
    $part SetPinNumbersAreVisible 1
    $part SetPinNamesAreRotated 0
    $part SetPinNamesAreVisible 1
    $part NewDisplayProp [DboState] [$str "Part Reference"] [DboTclHelper_sMakeCPoint 0 -10] 0 $font 48
    $part NewDisplayProp [DboState] [$str "Value"] [DboTclHelper_sMakeCPoint 0 90] 0 $font 48
    # corpo
    $part NewBox [DboState] [DboTclHelper_sMakeCPoint 0 80] [DboTclHelper_sMakeCPoint 100 0] 0 0
    # pin: name type startX startY hotX hotY pos
    set tpsPins {
        {IN  7    0 60 -20 60 0 1}
        {GND 7    0 20 -20 20 1 2}
        {EN  0    0 40 -20 40 2 3}
        {NC  4  100 20 120 20 3 4}
        {OUT 7  100 60 120 60 4 5}
    }
    foreach pd $tpsPins {
        lassign $pd pn ptype sx sy hx hy ppos pnum
        set pin [$part NewSymbolPinScalar [DboState] [$str $pn] $ptype [DboTclHelper_sMakeCPoint $sx $sy] [DboTclHelper_sMakeCPoint $hx $hy] 1 $ppos]
        if {$pin eq "NULL"} { lappend out "ERR pin $pn"; continue }
        $pin SetIsLong 0
        $pin SetIsClock 0
        $pin SetIsDot 0
        $pin SetIsLeftPointing 0
        $pin SetIsRightPointing 0
        $pin SetIsNetStyle 0
        $pin SetIsNoConnect 0
        $pin SetIsGlobal 0
        $pin SetIsNumberVisible 1
    }
    # device con i numeri di pin
    set dev [$pkg NewDevice [$str "U"] 0 $cell [DboState]]
    foreach pd $tpsPins {
        lassign $pd pn ptype sx sy hx hy ppos pnum
        $dev NewPinNumber [$str $pnum] [DboTclHelper_sMakeInt $ppos]
    }
    $flib SavePackageAll $pkg
    $flib SavePart $part
    lappend out "TPS7A0233DBVR: pins=[$part GetPinCount [DboState]] pkg=$pkg cell=$cell dev=$dev"

    # ================= SC20S-7PF20PPM =================
    set pname2 "SC20S-7PF20PPM"
    set pkg2 [$flib NewPackage [$str "XTAL-2012"] [DboState]]
    $pkg2 SetReferenceTemplate [$str "Y"]
    $pkg2 SetPCBLib [$str ""]
    $pkg2 SetPCBFootprint [$str "xtal_2012"]
    set cell2 [$flib NewCell [$str $pname2] [DboState]]
    set part2 [$flib NewPart [$str "$pname2.Normal"] [DboState]]
    $cell2 AddPart $part2
    $part2 SetBoundingBox [DboTclHelper_sMakeCRect 0 20 20 0]
    $part2 SetReference [$str "Y"]
    $part2 SetPartValue [$str $pname2]
    $part2 SetCellPtr $cell2
    $part2 SetPackagePtr $pkg2
    $part2 SetPinNumbersAreVisible 1
    $part2 SetPinNamesAreRotated 0
    $part2 SetPinNamesAreVisible 1
    $part2 NewDisplayProp [DboState] [$str "Part Reference"] [DboTclHelper_sMakeCPoint 0 -8] 0 $font 48
    $part2 NewDisplayProp [DboState] [$str "Value"] [DboTclHelper_sMakeCPoint 0 26] 0 $font 48
    # glifo cristallo: piastra sinistra, piastra destra, corpo
    $part2 NewLine [DboState] [DboTclHelper_sMakeCPoint 4 1] [DboTclHelper_sMakeCPoint 4 19] 0 0
    $part2 NewLine [DboState] [DboTclHelper_sMakeCPoint 16 1] [DboTclHelper_sMakeCPoint 16 19] 0 0
    $part2 NewBox [DboState] [DboTclHelper_sMakeCPoint 7 18] [DboTclHelper_sMakeCPoint 13 2] 0 0
    set xtalPins {
        {1 4   0 10 -10 10 0 1}
        {2 4  20 10  30 10 1 2}
    }
    foreach pd $xtalPins {
        lassign $pd pn ptype sx sy hx hy ppos pnum
        set pin [$part2 NewSymbolPinScalar [DboState] [$str $pn] $ptype [DboTclHelper_sMakeCPoint $sx $sy] [DboTclHelper_sMakeCPoint $hx $hy] 1 $ppos]
        if {$pin eq "NULL"} { lappend out "ERR pin $pn"; continue }
        $pin SetIsLong 0
        $pin SetIsClock 0
        $pin SetIsDot 0
        $pin SetIsLeftPointing 0
        $pin SetIsRightPointing 0
        $pin SetIsNetStyle 0
        $pin SetIsNoConnect 0
        $pin SetIsGlobal 0
        $pin SetIsNumberVisible 1
    }
    set dev2 [$pkg2 NewDevice [$str "Y"] 0 $cell2 [DboState]]
    foreach pd $xtalPins {
        lassign $pd pn ptype sx sy hx hy ppos pnum
        $dev2 NewPinNumber [$str $pnum] [DboTclHelper_sMakeInt $ppos]
    }
    $flib SavePackageAll $pkg2
    $flib SavePart $part2
    lappend out "SC20S-7PF20PPM: pins=[$part2 GetPinCount [DboState]] pkg=$pkg2"

    # salvataggio libreria
    $lSession MarkAllLibForSave $flib
    set rc [catch {$lSession SaveLib $flib} e]
    lappend out "SaveLib rc=$rc"
    return [join $out "\n"]
}
fence_build_symbols
