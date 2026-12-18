# Sonda in SOLA LETTURA: stato della sessione Capture (design, schemi, pagine, istanze).
# Env: si legge DBO. Nessuna modifica al design.
proc fence_probe_design {} {
    set out {}
    set null NULL
    set st [DboState]
    set dsn [$::DboSession_s_pDboSession GetActiveDesign]
    if {$dsn eq $null} { $st -delete; return "ERR: nessun design attivo" }

    # nome design
    set c [DboTclHelper_sMakeCString]
    $dsn GetRootName $c
    lappend out "design=[DboTclHelper_sGetConstCharPtr $c]"
    $dsn GetName $c
    lappend out "name=[DboTclHelper_sGetConstCharPtr $c]"

    set schIter [$dsn NewViewsIter $st $::IterDefs_SCHEMATICS]
    set view [$schIter NextView $st]
    while {$view ne $null} {
        set sch [DboViewToDboSchematic $view]
        $sch GetName $c
        set sname [DboTclHelper_sGetConstCharPtr $c]
        set pageIter [$sch NewPagesIter $st]
        set page [$pageIter NextPage $st]
        set npages 0
        set ninst 0
        set refs {}
        while {$page ne $null} {
            incr npages
            $page GetName $c
            set pname [DboTclHelper_sGetConstCharPtr $c]
            set instIter [$page NewPartInstsIter $st]
            set inst [$instIter NextPartInst $st]
            set npr 0
            while {$inst ne $null} {
                incr ninst
                incr npr
                if {[$inst GetObjectType] == $::DboBaseObject_PLACED_INSTANCE} {
                    set pl [DboPartInstToDboPlacedInst $inst]
                    set cn [DboTclHelper_sMakeCString "Reference"]
                    set cv [DboTclHelper_sMakeCString]
                    $pl GetEffectivePropStringValue $cn $cv > $null
                    lappend refs [DboTclHelper_sGetConstCharPtr $cv]
                }
                set inst [$instIter NextPartInst $st]
            }
            delete_DboPagePartInstsIter $instIter
            lappend out "page '$pname' parts=$npr"
            set page [$pageIter NextPage $st]
        }
        delete_DboSchematicPagesIter $pageIter
        lappend out "schematic '$sname' pages=$npages total_inst=$ninst"
        set view [$schIter NextView $st]
    }
    delete_DboLibViewsIter $schIter
    $st -delete
    return "OK:[join $out " | "]"
}
fence_probe_design
