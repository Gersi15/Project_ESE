# Verifica FENCING_LIB_NEW (copia): elenco part, celle, package; dettagli su 2 part copiati
set lSession $::DboSession_s_pDboSession
DboSession -this $lSession
set str DboTclHelper_sMakeCString
set st [DboState]
set out ""
set lib [$lSession GetLib [$str "C:/Users/Samuel/Desktop/ESE Project/work/flnew_check.OLB"] $st]
if {$lib eq "NULL"} { return "ERR GetLib" }

set n 0
set pi [$lib NewPartsIter [DboState]]
while {1} {
    set p [$pi NextPart [DboState]]
    if {$p eq "NULL"} break
    incr n
    set nm [DboTclHelper_sMakeCString]; $p GetName $nm
    set pn [DboTclHelper_sGetConstCharPtr $nm]
    append out "part $pn pins=[$p GetPinCount [DboState]] cell=[expr {[$p GetCellPtr] ne "NULL"}] pkg=[expr {[$p GetPackagePtr] ne "NULL"}]\n"
}
append out "TOT part=$n\n"

# dettagli part OPA333AIDBVR.Normal
set pi [$lib NewPartsIter [DboState]]
while {1} {
    set p [$pi NextPart [DboState]]
    if {$p eq "NULL"} break
    set nm [DboTclHelper_sMakeCString]; $p GetName $nm
    set pn [DboTclHelper_sGetConstCharPtr $nm]
    if {$pn eq "OPA333AIDBVR.Normal" || $pn eq "2N7002.Normal"} {
        append out "\n== $pn\n"
        set pit [$p NewLPinsIter [DboState]]
        while {1} {
            set pin [$pit NextPin [DboState]]
            if {$pin eq "NULL"} break
            set n1 [DboTclHelper_sMakeCString]; $pin GetName $n1
            set sp [$pin GetStartPoint [DboState]]; set hp [$pin GetHotSpot [DboState]]
            append out "   pin [DboTclHelper_sGetConstCharPtr $n1] type=[$pin GetPinType [DboState]] pos=[$pin GetPinPosition [DboState]] start=([DboTclHelper_sGetCPointX $sp],[DboTclHelper_sGetCPointY $sp]) hot=([DboTclHelper_sGetCPointX $hp],[DboTclHelper_sGetCPointY $hp])\n"
        }
        set dpi [$p NewDisplayPropsIter [DboState]]
        while {1} {
            set dp [$dpi NextProp [DboState]]
            if {$dp eq "NULL"} break
            set dn [DboTclHelper_sMakeCString]; $dp GetName $dn
            append out "   dispprop: [DboTclHelper_sGetConstCharPtr $dn]\n"
        }
        set pkg [$p GetPackagePtr]
        if {$pkg ne "NULL"} {
            set dv [$pkg NewDevicesIter [DboState]]
            while {1} {
                set d [$dv NextDevice [DboState]]
                if {$d eq "NULL"} break
                set nums {}
                set k [$d GetPinCount [DboState]]
                for {set i 0} {$i < $k} {incr i} {
                    set q [DboTclHelper_sMakeCString]; $d GetPinNumber $i $q
                    lappend nums [DboTclHelper_sGetConstCharPtr $q]
                }
                append out "   device pin numbers: [join $nums { , }]\n"
            }
        }
    }
}
return $out
