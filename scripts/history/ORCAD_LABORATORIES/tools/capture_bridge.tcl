# ----------------------------------------------------------------------------
# capture_bridge.tcl  --  bridge Tcl per pilotare OrCAD Capture da Python
#
# Uso (dentro Capture, una volta per sessione):
#     View -> Command Window
#     source C:/ORCAD_LABORATORIES/tools/capture_bridge.tcl
#   (poi parte da sola ad ogni avvio se il file capFenceBridgeInit.tcl e' in capAutoLoad)
#
# Protocollo TCP su 127.0.0.1:47800 (una richiesta per connessione):
#     client ->  "<nbyte>\n<script in ASCII/UTF-8>"
#     server ->  "<nbyte>\n<OK:...  oppure  ERR:...>"  e poi chiude
# ----------------------------------------------------------------------------

namespace eval ::fencebridge {
    variable port 47800
    variable server ""
    variable buffers
    array set buffers {}
}

proc ::fencebridge::status {} {
    variable server
    variable port
    if {$server eq ""} { return "not listening" }
    return "listening on 127.0.0.1:$port"
}

proc ::fencebridge::start {{p_port 47800}} {
    variable server
    variable port
    if {$server ne ""} { return "OK: [::fencebridge::status]" }
    set port $p_port
    if {[catch {socket -server ::fencebridge::accept $port} s]} {
        return "ERR: cannot listen on port $port: $s"
    }
    set server $s
    return "OK: [::fencebridge::status]"
}

proc ::fencebridge::stop {} {
    variable server
    if {$server ne ""} { catch {close $server} }
    set server ""
    return "OK: stopped"
}

proc ::fencebridge::accept {chan addr port} {
    variable buffers
    fconfigure $chan -blocking 0 -buffering none -translation binary
    set buffers($chan) ""
    fileevent $chan readable [list ::fencebridge::readable $chan]
}

proc ::fencebridge::respond {chan text} {
    set rb [encoding convertto utf-8 $text]
    catch {
        fconfigure $chan -blocking 1
        puts -nonewline $chan "[string length $rb]\n$rb"
        flush $chan
    }
    catch {close $chan}
}

proc ::fencebridge::readable {chan} {
    variable buffers
    if {[catch {read $chan} chunk]} {
        catch {close $chan}
        catch {unset buffers($chan)}
        return
    }
    if {$chunk eq ""} {
        if {[eof $chan]} {
            catch {close $chan}
            catch {unset buffers($chan)}
        }
        return
    }
    if {![info exists buffers($chan)]} { set buffers($chan) "" }
    append buffers($chan) $chunk
    set buf $buffers($chan)
    if {![regexp -indices {^([0-9]+)\n} $buf -> lenIdx]} { return }
    set len [string range $buf [lindex $lenIdx 0] [lindex $lenIdx 1]]
    set startIdx [expr {[lindex $lenIdx 1] + 2}]
    if {[string length $buf] < $startIdx + $len} { return }
    set script [string range $buf $startIdx [expr {$startIdx + $len - 1}]]
    catch {unset buffers($chan)}
    catch {fileevent $chan readable {}}
    set code [catch {uplevel #0 $script} res]
    if {$code == 0} {
        set out "OK:$res"
    } elseif {$code == 1} {
        set out "ERR:$res\n$::errorInfo"
    } else {
        set out "ERR:return-code-$code $res"
    }
    ::fencebridge::respond $chan $out
}

# avvio automatico all'atto del source
::fencebridge::start
