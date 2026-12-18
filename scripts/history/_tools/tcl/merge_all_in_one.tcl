# ============================================================================
# merge_all_in_one.tcl - costruisce FENCING_LIB_NEW.OLB con TUTTI i simboli:
#  - i 2 nostri (TPS7A0233DBVR, SC20S-7PF20PPM) creati da zero
#  - i 16 SnapEDA copiati (cell + package + part)
# Uso: python _tools\capture_client.py --file _tools\tcl\merge_all_in_one.tcl
# ============================================================================

proc fence_merged {} {
    set lSession $::DboSession_s_pDboSession
    DboSession -this $lSession
    set str DboTclHelper_sMakeCString
    set out {}

    set newfile "C:/ORCAD_LABORATORIES/workspace/libraries/symbols/FENCING_LIB_NEW.OLB"
    catch {file delete -force $newfile}
    set st [DboState]
    set lib [$lSession CreateLib [$str $newfile] $st]
    if {$lib eq "NULL"} { return "ERR: CreateLib fallita" }
    lappend out "nuova libreria creata"

    set font [DboTclHelper_sMakeLOGFONT "Arial" 8 0 0 0 400 0 0 0 0 7 0 1 16]

    # ---------------- TPS7A0233DBVR ----------------
    set pname "TPS7A0233DBVR"
    set pkg [$lib NewPackage [$str "SOT23-5_DBV"] [DboState]]
    $pkg SetReferenceTemplate [$str "U"]
    $pkg SetPCBLib [$str ""]
    $pkg SetPCBFootprint [$str "sot23-5_dbv"]
    set cell [$lib NewCell [$str $pname] [DboState]]
    set part [$lib NewPart [$str "$pname.Normal"] [DboState]]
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
    $part NewBox [DboState] [DboTclHelper_sMakeCPoint 0 80] [DboTclHelper_sMakeCPoint 100 0] 0 0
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
        $pin SetIsLong 0; $pin SetIsClock 0; $pin SetIsDot 0
        $pin SetIsLeftPointing 0; $pin SetIsRightPointing 0
        $pin SetIsNetStyle 0; $pin SetIsNoConnect 0; $pin SetIsGlobal 0
        $pin SetIsNumberVisible 1
    }
    set dev [$pkg NewDevice [$str "U"] 0 $cell [DboState]]
    foreach pd $tpsPins {
        lassign $pd pn ptype sx sy hx hy ppos pnum
        $dev NewPinNumber [$str $pnum] [DboTclHelper_sMakeInt $ppos]
    }
    $lib SavePackageAll $pkg
    $lib SavePart $part
    lappend out "creato TPS7A0233DBVR"

    # ---------------- SC20S-7PF20PPM ----------------
    set pname2 "SC20S-7PF20PPM"
    set pkg2 [$lib NewPackage [$str "XTAL-2012"] [DboState]]
    $pkg2 SetReferenceTemplate [$str "Y"]
    $pkg2 SetPCBLib [$str ""]
    $pkg2 SetPCBFootprint [$str "xtal_2012"]
    set cell2 [$lib NewCell [$str $pname2] [DboState]]
    set part2 [$lib NewPart [$str "$pname2.Normal"] [DboState]]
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
        $pin SetIsLong 0; $pin SetIsClock 0; $pin SetIsDot 0
        $pin SetIsLeftPointing 0; $pin SetIsRightPointing 0
        $pin SetIsNetStyle 0; $pin SetIsNoConnect 0; $pin SetIsGlobal 0
        $pin SetIsNumberVisible 1
    }
    set dev2 [$pkg2 NewDevice [$str "Y"] 0 $cell2 [DboState]]
    foreach pd $xtalPins {
        lassign $pd pn ptype sx sy hx hy ppos pnum
        $dev2 NewPinNumber [$str $pnum] [DboTclHelper_sMakeInt $ppos]
    }
    $lib SavePackageAll $pkg2
    $lib SavePart $part2
    lappend out "creato SC20S-7PF20PPM"

    # ---------------- i 16 SnapEDA ----------------
    set base "C:/ORCAD_LABORATORIES/workspace/libraries/symbols"
    set files {
        105164-0001.OLB 2N7002.OLB BLM18HE152SN1D.OLB BSS84.OLB CC2640R2FRHBT.OLB
        CEM-120342.OLB EVQ-P7C01P.OLB FTSH-105-01-L-D-K.OLB INA333AIDRGR.OLB
        LQM18DN100M70B.OLB MAX1555EZK+T.OLB OPA333AIDBVR.OLB
        SM02B-SRSS-TBLFSN.OLB TSX-3225_250000MF18X-G0.OLB USBLC6-2SC6.OLB WL-SMCW_0603.OLB
    }
    foreach f $files {
        set slib [$lSession GetLib [$str "$base/$f"] [DboState]]
        if {$slib eq "NULL"} { lappend out "ERR GetLib $f"; continue }
        set it [$slib NewPartsIter [DboState]]
        set sp [$it NextPart [DboState]]
        if {$sp eq "NULL"} { lappend out "ERR: nessun part in $f"; continue }
        set pnm [DboTclHelper_sMakeCString]; $sp GetName $pnm
        set partname [DboTclHelper_sGetConstCharPtr $pnm]
        set scell [$sp GetCellPtr]
        set spkg [$sp GetPackagePtr]
        set cnm [DboTclHelper_sMakeCString]; $scell GetName $cnm
        set cellname [DboTclHelper_sGetConstCharPtr $cnm]
        set knm [DboTclHelper_sMakeCString]; $spkg GetName $knm
        set pkgname [DboTclHelper_sGetConstCharPtr $knm]

        # NB: CopyPackageAll copia tutto il pacchetto: package + cell + part (con i pin)!
        # (CopyCell/CopyPart dati separatamente danno errore "name already exists")
        set s2 [DboState]
        set npkg [$lib CopyPackageAll $spkg [$str $pkgname] $s2]
        if {$npkg eq "NULL"} { lappend out "ERR CopyPackageAll $f"; continue }
        $lib SavePackageAll $npkg
        # trova il part creato e salvarlo
        set pi [$lib NewPartsIter [DboState]]
        set found 0
        while {1} {
            set p [$pi NextPart [DboState]]
            if {$p eq "NULL"} break
            set nm [DboTclHelper_sMakeCString]
            $p GetName $nm
            if {[DboTclHelper_sGetConstCharPtr $nm] eq $partname} {
                $lib SavePart $p
                incr found
                lappend out "ok $partname pins=[$p GetPinCount [DboState]]"
            }
        }
        if {$found == 0} { lappend out "WARN: part $partname non trovato dopo CopyPackageAll ($f)" }
    }

    $lSession MarkAllLibForSave $lib
    set rc [catch {$lSession SaveLib $lib} e]
    lappend out "SaveLib rc=$rc"
    $lSession RemoveLib $lib
    return [join $out "\n"]
}
fence_merged
