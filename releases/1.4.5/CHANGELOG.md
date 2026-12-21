# 1.4.5 · POP power normalization and verified high-resolution output

**Upgrade from 1.4.4.** Recalculate beam_only irradiance metrics from saved native ZBF files. The original ZBF files and ordinary grid results are unaffected.

- 修正原生 POP ZBF 功率归一化。每个采样点的模平方为该点功率，积分功率直接求和，峰值辐照度按单元面积换算。
- 2048² 和 4096² 使用 beam_only=true 及 save_output_beam=true。保留复场文件，省略大网格 JSON。
- 两项旧原生测试显式使用 full 工具目录，避免在 compact 模式下直接调用不存在的工具名。
- Compact example after loading a suitable sequential model:

~~~json
{"capability_id":"tool:run_pop","arguments":{"request":{"x_sampling":"S_4096x4096","y_sampling":"S_4096x4096","beam_only":true}}}
~~~

## Verification

OpticStudio 2026 R1 on Windows. Native POP, tolerancing including Monte Carlo, and high-resolution POP tests passed. The installed wheel passed compact schema discovery and the native beam-only test. At 128² the native grid and ZBF peak and integrated power agree. A nominal 1 W test beam yielded 1.00000000001038 W at 4096². This checks normalization, not optical accuracy of arbitrary models.

Unit tests 3883 passed, 13 skipped.

## SHA-256
- zemax_standalone_mcp-1.4.5-py3-none-any.whl E4907E11352816944BAE7E57FDC246A1D9647FA366178F1271B53F634826C4DF
- zemax-standalone-mcp-1.4.5-windows-x64.zip 3C62F534DC3F5948225CA10DB42045B22A4B628BA0F4224DA264BA331400490E
