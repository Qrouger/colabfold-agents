FULL("p/2026-12-14T21",[
"flash90K mixed and long resident bias can mask padding once in shared memory on each bias arrival. Consumer threads cover 32 rows × 16 keys twice per plane, then bar.sync 1,512. Handle 33–48 live keys in the 64-key variant on 833–896.\nAt 783 default 1286 → 1261 µs, at 390 default 182 → 177 µs. Wider tails gained up to 7%. All 720 length/mode and 69 rising-bias checks matched. WARP kvOff plus waiting for K/V after loading resident bias looks additive in a separate probe."
]);
