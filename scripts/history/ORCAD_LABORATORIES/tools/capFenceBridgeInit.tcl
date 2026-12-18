# Auto-load del bridge Tcl del Fencing Hit Detector (avvia il socket su 127.0.0.1:47800).
# File gestito dal progetto ESE (Samuel): non e' parte dell'installazione Cadence.
if {[catch {source "C:/ORCAD_LABORATORIES/tools/capture_bridge.tcl"} _fence_err]} {
    # in caso di errore non bloccare l'avvio di Capture
    catch {puts "fencebridge autoload error: $_fence_err"}
}
