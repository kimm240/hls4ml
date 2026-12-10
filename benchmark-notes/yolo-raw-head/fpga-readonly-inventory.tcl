open_hw_manager
if {[catch {connect_hw_server -url localhost:3121} err]} {
  puts "INVENTORY_CONNECT_ERROR: $err"
  exit 1
}
set targets [get_hw_targets -quiet]
puts "INVENTORY_TARGET_COUNT: [llength $targets]"
foreach target $targets {
  puts "INVENTORY_TARGET: $target"
  if {[catch {open_hw_target $target} err]} {
    puts "INVENTORY_TARGET_OPEN_ERROR: $err"
    continue
  }
  foreach dev [get_hw_devices -quiet] {
    puts "INVENTORY_DEVICE: $dev PART=[get_property PART $dev]"
  }
  catch {close_hw_target $target}
}
disconnect_hw_server
close_hw_manager
exit
