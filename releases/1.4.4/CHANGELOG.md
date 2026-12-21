# 1.4.4 · High-resolution POP / 大网格物理光学传播（预发布）

**Native validation pending.** The license check returned INVALID_LICENSE before native propagation or tolerancing could start. Keep 1.4.3 for validated workflows until the new native tests pass on a licensed installation.

## 接口变化

- run_pop 和 run_pop_convergence 接受 S_2048x2048、S_4096x4096。任意一轴超过 1024 时必须显式设置 beam_only=true，并保留 save_output_beam=true。原有低分辨率默认行为不变。
- 该模式省略原生文本和 JSON 网格。用返回的 beam_metadata 核对实际采样和间距，通过 beam 文件或 get_beam_file 读取复场。Irradiance 模式从二进制 ZBF 分块计算积分功率和峰值，偏振场按两个分量的模平方相加。收敛测试应在所有档位使用同一模式。
- 4096² 双精度标量复场单文件约 256 MiB，偏振约 512 MiB。实际可用采样取决于设备、处方和原生软件，按输出文件尺寸及数值收敛判断。

Example compact call after connecting and opening a sequential model with an appropriate input beam and window:

~~~json
{"capability_id":"tool:run_pop","arguments":{"request":{"x_sampling":"S_4096x4096","y_sampling":"S_4096x4096","beam_only":true,"save_output_beam":true}}}
~~~

## Verification

- 3,883 unit tests passed, 13 skipped. Installed wheel smoke test passed in compact mode (11 tools, 146 analysis kinds).
- A synthetic 4096² scalar binary ZBF with uniform complex amplitude 0.6 + 0.8i and unit area produced unit peak and integrated power.
- 本机许可检查阻塞原生测试。恢复许可后运行 pytest --run-zemax tests/native/test_pop_beam_only_live.py tests/native/test_pop_live.py tests/native/test_tolerancing_live.py。尚未确认原生大网格输出、阵列传播精度或本机公差抽样结果。

## SHA-256
- zemax_standalone_mcp-1.4.4-py3-none-any.whl 7900CFDFB0582A9A22C7DC80D9ABAB22C87DCA09259418FD5EF579013E9FAE94
- zemax-standalone-mcp-1.4.4-windows-x64.zip F4FF2D1F59987F639DE8D2818EC447A50EE300D8AC407DDB1E9E645C65F007F1
