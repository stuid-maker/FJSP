"""
FJSP 模拟退火求解 —— 主程序

功能：
  1. 加载 Instance 0 数据
  2. 多次运行 SA 求解
  3. 输出最优调度方案
  4. 绘制甘特图和收敛曲线
  5. 参数敏感性分析（对比不同 alpha 值的效果）
"""

import os
import sys

from fjsp_data import load_instance0, print_instance
from schedule import build_op_index, decode
from sa_solver import simulated_annealing, multi_start_sa
from visualization import (
    plot_gantt, plot_convergence, plot_multi_convergence,
    plot_parameter_comparison,
)

# 输出目录
try:
    _base = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _base = os.getcwd()
OUTPUT_DIR = os.path.join(_base, "output")


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def print_schedule_detail(schedule, instance):
    """打印调度方案的详细信息"""
    print("\n调度方案详情:")
    print(f"  {'工件':>4s}  {'工序':>4s}  {'机器':>4s}  {'开始':>6s}  {'结束':>6s}  {'时长':>6s}")
    print("  " + "-" * 42)
    for job_id, op_id, machine_id, start, end in schedule:
        print(
            f"  J{job_id+1:>3d}  O{op_id+1:>3d}  M{machine_id:>3d}  "
            f"{start:>6d}  {end:>6d}  {end-start:>6d}"
        )


def run_main_experiment(instance):
    """主实验：多次运行 SA 并输出结果"""
    print("=" * 60)
    print("主实验：多次运行模拟退火")
    print("=" * 60)
    print()

    sa_params = dict(
        alpha=0.97,
        markov_length=400,
        max_no_improve=60,
        neighbor_weights=(0.4, 0.3, 0.3),
        greedy_ratio=0.3,
        verbose=True,
    )

    best_result, all_results = multi_start_sa(
        instance, n_runs=5, **sa_params
    )

    # 解码最优解
    flat_to_pair, pair_to_flat = build_op_index(instance)
    makespan, schedule = decode(
        best_result.best_solution, instance, flat_to_pair, pair_to_flat
    )

    print_schedule_detail(schedule, instance)
    print(f"\n最优 Makespan: {makespan}")

    if instance.optimal_makespan:
        gap = (makespan - instance.optimal_makespan) / instance.optimal_makespan * 100
        print(f"已知最优解: {instance.optimal_makespan}")
        print(f"差距: {gap:.2f}%")

    # 绘制图表
    plot_gantt(
        schedule, instance, makespan,
        save_path=os.path.join(OUTPUT_DIR, "gantt_chart.png")
    )
    plot_convergence(
        best_result.history, instance,
        save_path=os.path.join(OUTPUT_DIR, "convergence.png")
    )
    plot_multi_convergence(
        all_results, instance,
        save_path=os.path.join(OUTPUT_DIR, "multi_convergence.png")
    )

    return best_result, all_results


def run_parameter_analysis(instance):
    """参数敏感性分析：对比不同 alpha 值"""
    print()
    print("=" * 60)
    print("参数敏感性分析：降温系数 alpha")
    print("=" * 60)
    print()

    alpha_values = [0.90, 0.93, 0.95, 0.97, 0.99]
    alpha_makespans = []

    for alpha in alpha_values:
        print(f"--- alpha = {alpha} ---")
        result = simulated_annealing(
            instance,
            alpha=alpha,
            markov_length=300,
            max_no_improve=50,
            verbose=False,
        )
        alpha_makespans.append(result.best_makespan)
        print(f"  Makespan = {result.best_makespan}, 用时 {result.elapsed_time:.2f}s")

    plot_parameter_comparison(
        "alpha (降温系数)", alpha_values, alpha_makespans,
        save_path=os.path.join(OUTPUT_DIR, "param_alpha.png")
    )

    # 邻域权重对比
    print()
    print("=" * 60)
    print("参数敏感性分析：邻域权重")
    print("=" * 60)
    print()

    weight_configs = [
        ("均匀 (0.33,0.33,0.34)", (0.33, 0.33, 0.34)),
        ("偏机器 (0.6,0.2,0.2)", (0.6, 0.2, 0.2)),
        ("偏交换 (0.2,0.6,0.2)", (0.2, 0.6, 0.2)),
        ("偏插入 (0.2,0.2,0.6)", (0.2, 0.2, 0.6)),
        ("推荐 (0.4,0.3,0.3)", (0.4, 0.3, 0.3)),
    ]

    weight_names = []
    weight_makespans = []

    for name, weights in weight_configs:
        print(f"--- {name} ---")
        result = simulated_annealing(
            instance,
            alpha=0.97,
            markov_length=300,
            max_no_improve=50,
            neighbor_weights=weights,
            verbose=False,
        )
        weight_names.append(name.split(" ")[0])
        weight_makespans.append(result.best_makespan)
        print(f"  Makespan = {result.best_makespan}, 用时 {result.elapsed_time:.2f}s")

    plot_parameter_comparison(
        "邻域权重策略", weight_names, weight_makespans,
        save_path=os.path.join(OUTPUT_DIR, "param_weights.png")
    )


def main():
    # 加载数据
    instance = load_instance0()
    print_instance(instance)

    ensure_output_dir()

    # 主实验
    best_result, all_results = run_main_experiment(instance)

    # 参数分析
    run_parameter_analysis(instance)

    print()
    print("=" * 60)
    print("所有实验完成！输出文件保存在:", OUTPUT_DIR)
    print("=" * 60)


if __name__ == "__main__":
    main()
