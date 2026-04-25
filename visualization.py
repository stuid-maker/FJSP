"""
可视化模块

提供甘特图绘制和收敛曲线绘制功能，用于展示调度方案和算法收敛过程。
"""

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# 支持中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 工件颜色方案（最多支持 20 个工件）
JOB_COLORS = [
    '#4E79A7', '#F28E2B', '#E15759', '#76B7B2', '#59A14F',
    '#EDC948', '#B07AA1', '#FF9DA7', '#9C755F', '#BAB0AC',
    '#86BCB6', '#8CD17D', '#B6992D', '#499894', '#E15759',
    '#F1CE63', '#D37295', '#A0CBE8', '#FFBE7D', '#8CD17D',
]


def _safe_show():
    """仅在交互后端时调用 plt.show()"""
    backend = matplotlib.get_backend().lower()
    if 'agg' not in backend:
        plt.show()


def plot_gantt(schedule, instance, makespan, save_path=None):
    """绘制甘特图

    Args:
        schedule: decode() 返回的调度方案列表
                  [(job_id, op_id, machine_id, start, end), ...]
        instance: FJSP 实例
        makespan: 最大完工时间
        save_path: 图片保存路径，None 则仅显示
    """
    n_machines = instance.n_machines
    fig, ax = plt.subplots(figsize=(14, max(4, n_machines * 0.8)))

    bar_height = 0.6

    for job_id, op_id, machine_id, start, end in schedule:
        color = JOB_COLORS[job_id % len(JOB_COLORS)]
        duration = end - start

        ax.barh(
            machine_id, duration, left=start, height=bar_height,
            color=color, edgecolor='black', linewidth=0.5, alpha=0.85
        )

        label = f"J{job_id+1},{op_id+1}"
        ax.text(
            start + duration / 2, machine_id, label,
            ha='center', va='center', fontsize=7, fontweight='bold', color='white'
        )

    ax.set_yticks(range(n_machines))
    ax.set_yticklabels([f'M{i}' for i in range(n_machines)])
    ax.set_xlabel('时间')
    ax.set_ylabel('机器')
    ax.set_title(f'{instance.name} — 甘特图 (Makespan = {makespan})')
    ax.set_xlim(0, makespan * 1.05)
    ax.invert_yaxis()

    legend_patches = []
    for i in range(instance.n_jobs):
        patch = mpatches.Patch(
            color=JOB_COLORS[i % len(JOB_COLORS)],
            label=f'Job {i+1}'
        )
        legend_patches.append(patch)
    ax.legend(handles=legend_patches, loc='upper right', fontsize=8)

    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"  甘特图已保存: {save_path}")
    _safe_show()
    plt.close()


def plot_convergence(history, instance=None, save_path=None):
    """绘制收敛曲线

    Args:
        history: [(iteration, best_makespan), ...] 列表
        instance: FJSP 实例（用于标注最优解参考线）
        save_path: 图片保存路径
    """
    iters = [h[0] for h in history]
    costs = [h[1] for h in history]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(iters, costs, 'b-', linewidth=1.5, label='最优 makespan')

    if instance and instance.optimal_makespan:
        ax.axhline(
            y=instance.optimal_makespan, color='r', linestyle='--',
            linewidth=1, label=f'已知最优 ({instance.optimal_makespan})'
        )

    ax.set_xlabel('迭代次数')
    ax.set_ylabel('Makespan')
    ax.set_title('模拟退火收敛曲线')
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"  收敛曲线已保存: {save_path}")
    _safe_show()
    plt.close()


def plot_multi_convergence(all_results, instance=None, save_path=None):
    """绘制多次运行的收敛曲线对比图"""
    fig, ax = plt.subplots(figsize=(10, 5))

    for idx, result in enumerate(all_results):
        iters = [h[0] for h in result.history]
        costs = [h[1] for h in result.history]
        ax.plot(
            iters, costs, linewidth=1.2, alpha=0.7,
            label=f'Run {idx+1} (best={result.best_makespan})'
        )

    if instance and instance.optimal_makespan:
        ax.axhline(
            y=instance.optimal_makespan, color='r', linestyle='--',
            linewidth=1, label=f'已知最优 ({instance.optimal_makespan})'
        )

    ax.set_xlabel('迭代次数')
    ax.set_ylabel('Makespan')
    ax.set_title('多次运行收敛曲线对比')
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"  多次运行收敛曲线已保存: {save_path}")
    _safe_show()
    plt.close()


def plot_parameter_comparison(param_name, param_values, makespans, save_path=None):
    """绘制参数敏感性分析柱状图

    Args:
        param_name: 参数名称（如 "alpha"）
        param_values: 参数取值列表
        makespans: 对应的 makespan 结果列表
        save_path: 保存路径
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    x = np.arange(len(param_values))
    bars = ax.bar(x, makespans, width=0.5, color='#4E79A7', edgecolor='black')

    for bar, val in zip(bars, makespans):
        ax.text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() + 2,
            str(val), ha='center', va='bottom', fontsize=10
        )

    ax.set_xticks(x)
    ax.set_xticklabels([str(v) for v in param_values])
    ax.set_xlabel(param_name)
    ax.set_ylabel('Makespan')
    ax.set_title(f'参数敏感性分析 — {param_name}')
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"  参数分析图已保存: {save_path}")
    _safe_show()
    plt.close()
