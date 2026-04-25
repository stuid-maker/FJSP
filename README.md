# FJSP — 基于模拟退火算法的柔性作业车间调度问题求解

Flexible Job-shop Scheduling Problem solved by Simulated Annealing.

## 问题描述

柔性作业车间调度问题（FJSP）：给定 n 个工件和 m 台机器，每个工件包含若干道工序且顺序固定，每道工序可在多台可选机器上加工（加工时间因机器而异）。目标是确定每道工序的加工机器和各机器上的工序顺序，使所有工件的总完工时间（Makespan）最小。

## 项目结构

```
FJSP_SA/
├── fjsp_data.py          # FJSP 数据定义与 Instance 0 测试用例
├── schedule.py           # 双向量编码、解码、makespan 计算、邻域操作
├── sa_solver.py          # 模拟退火求解器
├── visualization.py      # 甘特图与收敛曲线绘制
├── main.py               # 主程序入口（运行实验 + 参数分析）
├── generate_report.py    # 自动生成 Word 格式报告
├── report.md             # Markdown 格式实验报告
├── requirements.txt      # Python 依赖
└── output/               # 输出目录（图表 + 报告）
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行完整实验（含多次求解 + 参数分析 + 图表生成）
python main.py

# 生成 Word 格式报告
pip install python-docx
python generate_report.py
```

## 算法概要

- **编码**：双向量编码（MA 机器分配 + OS 工序排列）
- **邻域**：机器变更 (40%) + 工序交换 (30%) + 工序插入 (30%)
- **降温**：几何降温 T(k+1) = 0.97 × T(k)，Markov 链长度 400
- **初温**：预热阶段自适应估算，初始接受率约 80%

## 实验结果

在 Instance 0（5 工件、6 机器、15 道工序）上：

| 指标 | 结果 |
|------|------|
| 已知最优 | 468 |
| 算法最优 | **468** |
| 5次平均 | 469.8 |
| 命中最优比率 | 4/5 (80%) |
| 平均运行时间 | < 0.5s |

![甘特图](output/gantt_chart.png)

## 依赖

- Python >= 3.9
- numpy >= 1.21
- matplotlib >= 3.5
- python-docx >= 1.0 (仅生成 Word 报告时需要)
