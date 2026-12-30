FULL("p/2026-12-16T11",[
"Retested Neon d0765f90 and Opus aec0cde3 bias alignment on the PCIe\n114-SM paired-query path. Rounding four-head fused grid bias rows\nto 32 halves at 833–1400 saved 172/103, 309/157 and 431/266 ms\n(default/half) on 1000, 1200 and 1400 with 1024 MSA rows. Seven-size\nmeans vs 28175e1 moved 1.702→1.717× and 1.498→1.505×. The 1305\ncase already had aligned pitch. One 64×128 TMA box showed no\nconsistent benefit over two 64×64 loads. dev/probes/tri90.py\nnow compares different physical pitches on identical data."
]);
