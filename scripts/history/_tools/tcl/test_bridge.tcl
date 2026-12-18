# test basilare: stato bridge + nome del design attivo (se c'e')
set _out [list "bridge=[::fencebridge::status]"]
if {[catch {
    set _s $::DboSession_s_pDboSession
    DboSession -this $_s
    set _d [$_s GetActiveDesign]
    if {$_d eq "NULL"} {
        lappend _out "design=NULL"
    } else {
        set _n [DboTclHelper_sMakeCString]
        $_d GetRootName $_n
        lappend _out "design=[DboTclHelper_sGetConstCharPtr $_n]"
    }
} _e]} {
    lappend _out "err=$_e"
}
join $_out " | "
