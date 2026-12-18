# =============================================================================
# 02_list_library.tcl  -  read-only listing of an OrCAD symbol library (.OLB)
# Prints every part: package, reference prefix, PCB footprint, and each pin
# as  number=name(type). Also says whether the footprint .psm exists on disk.
#
#   cd C:\Cadence\OrCADX_26.1\tools\bin
#   tclsh.exe C:/Cadence/ESE/scripts/02_list_library.tcl [library.OLB]
# Default library: FENCING_LIB_v2.OLB
# =============================================================================
set SYMDIR "C:/Cadence/ESE/ORCAD_LABORATORIES/workspace/libraries/symbols"
set FPDIR  "C:/Cadence/ESE/ORCAD_LABORATORIES/workspace/libraries/footprints"
set LIB [expr {[llength $argv] > 0 ? [lindex $argv 0] : "$SYMDIR/FENCING_LIB_v2.OLB"}]

if {[info commands DboTclHelper_sCreateSession] eq ""} {
    load orDb_Dll_Tcl64.dll DboTclWriteBasic
}
proc str {c} { return [DboTclHelper_sGetConstCharPtr $c] }
proc objname {o} { set c [DboTclHelper_sMakeCString]; $o GetName $c; return [str $c] }

set psm {}
foreach f [glob -nocomplain -directory $FPDIR *.psm] { lappend psm [string tolower [file rootname [file tail $f]]] }

set s  [DboTclHelper_sCreateSession]
set st [DboState]
set lib [$s GetLib [DboTclHelper_sMakeCString $LIB] $st]
if {$lib eq "NULL"} { puts "ERROR: cannot open $LIB"; exit 1 }
puts "Library: $LIB"

set n 0
set missing {}
set it [$lib NewPartsIter $st]
while {[set p [$it NextPart $st]] ne "NULL"} {
    incr n
    set pkg [$p GetPackagePtr]
    set fpc [DboTclHelper_sMakeCString]; $pkg GetPCBFootprint $fpc; set fp [str $fpc]
    set rc [DboTclHelper_sMakeCString]; $pkg GetReferenceTemplate $rc
    set ok [expr {[string tolower $fp] in $psm ? "on disk" : "MISSING"}]
    if {$ok eq "MISSING"} { lappend missing $fp }
    # pin names by position
    set names {}
    set pi [$p NewPinsIter $st]
    while {[set pin [$pi NextPin $st]] ne "NULL"} {
        set c [DboTclHelper_sMakeCString]; $pin GetPinName $c
        lappend names [$pin GetPinPosition $st] [list [str $c] [$pin GetPinType $st]]
    }
    # pin numbers from the first device
    set dev [$pkg GetDevice 0 $st]
    set pins {}
    foreach {pos nt} $names {
        set num "?"
        if {$dev ne "NULL"} {
            set c [DboTclHelper_sMakeCString]
            catch {$dev GetPinNumber $pos $c; set num [str $c]}
        }
        lappend pins "$num=[lindex $nt 0]([lindex $nt 1])"
    }
    puts [format "%-26s pkg=%-24s ref=%-3s fp=%-22s (%s)" [objname $p] [objname $pkg] [str $rc] $fp $ok]
    puts "      pins: [join $pins {  }]"
}
puts "$n parts. Footprints not on disk yet: [lsort -unique $missing]"
DboTclHelper_sDeleteSession $s
