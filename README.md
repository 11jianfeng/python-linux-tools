# python-linux-tools

一些在 Linux / Termux 上比较实用的小工具集合，纯 Python 3，尽量零第三方依赖
一些在 Linux / Termux 上比较有趣的小玩具集合

## 工具列表

| 工具 | 说明 | 依赖 |
|------|------|------|
| [pytree](tools/pytree.py) | 树形显示目录结构，支持颜色、深度限制、排除模式 | 标准库 |
| [sysinfo](tools/sysinfo.py) | 系统信息一览：CPU / 内存 / 磁盘 / 网络 / uptime，支持 JSON 输出 | 标准库 |
| [du](tools/du.py) | 磁盘占用统计，支持深度/排序/Top N/大小模式切换 | 标准库 |
| [df](tools/df.py) | 磁盘空间/inode 使用情况，支持类型显示与按路径过滤 | 标准库 |

## 快速开始

```bash
git clone https://github.com/11jianfeng/python-linux-tools.git
cd python-linux-tools
chmod +x tools/*.py

./tools/pytree.py --help
./tools/sysinfo.py
./games/Snake.py
```

Termux 上同样适用：

```bash
pkg install python git
git clone https://github.com/11jianfeng/python-linux-tools.git
cd python-linux-tools
chmod +x tools/*.py
./tools/sysinfo.py
./games/NumberGuessing.py
```

## 工具说明

<details>
<summary><b>pytree</b> — 目录树查看</summary>

```bash
./tools/pytree.py                # 当前目录
./tools/pytree.py /path -L 2     # 只显示两层
./tools/pytree.py -a             # 包含隐藏文件
./tools/pytree.py -I '*.pyc' '__pycache__'   # 排除模式
./tools/pytree.py -d             # 只显示目录
```

- 目录优先排序，符号链接显示目标
- 输出到管道时自动禁用颜色
- 遇到无权限目录跳过，不中断遍历

</details>

<details>
<summary><b>sysinfo</b> — 系统信息一览</summary>

```bash
./tools/sysinfo.py                       # 全部模块
./tools/sysinfo.py -s cpu,mem,disk       # 只看指定模块
./tools/sysinfo.py --json                # JSON 输出，方便脚本消费
./tools/sysinfo.py --no-color
```

- 自动识别 Termux，额外显示 Android 版本和内部存储
- 读 `/proc`、`/sys` 全部容错，缺文件不会崩
- 主 IP 通过 UDP connect 技巧获取，不实际发包

</details>

## 兼容性

- Python 3.8+
- Linux：完整支持
- Termux (Android)：支持，但受 Android 沙箱限制，部分 `/sys`、`/proc` 路径不可读，工具会自动降级
- 小玩具完全支持 舒适游玩

## License

MIT © 11jianfeng
