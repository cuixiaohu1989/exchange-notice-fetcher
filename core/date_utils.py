"""日期计算工具模块"""
from datetime import date, datetime, timedelta, timezone

BEIJING_TZ = timezone(timedelta(hours=8))


def beijing_today() -> date:
    """返回北京时间（UTC+8）的今天日期，避免 GitHub Actions UTC 时区偏移。"""
    return datetime.now(BEIJING_TZ).date()


class SkipFetchException(Exception):
    """周末跳过任务异常"""
    pass


# 滚动窗口天数：每次抓取最近 N 天（含当天）。
# 设为 4 天可覆盖「当天 + 前 3 天」，既能抓到当天新通知，
# 又能在单日/连续失败后自动补齐，且不依赖星期几判断。
LOOKBACK_DAYS = 4


def get_fetch_date_range() -> tuple[date, date]:
    """
    返回滚动抓取窗口（闭区间）：今天往前 LOOKBACK_DAYS 天 ~ 今天（含当天）。

    设计要点（2026-11-30 修复"延迟一天"）：
    - 旧逻辑 end=today-1，永远排除当天；周五发的通知周五抓不到，
      周末又整体跳过，只能等下周一才抓到，表现为"延迟一天/几天"。
    - 新逻辑窗口包含当天，且每天（含周末）都跑，当天通知当天即可入库。
    - 窗口重叠部分由 merge_results.py 的 notice_key 去重，不会重复入库。
    - 保留 SkipFetchException 定义以兼容旧 import，但不再抛出。

    Returns:
        (start_date, end_date) 闭区间
    """
    today = beijing_today()
    start = today - timedelta(days=LOOKBACK_DAYS - 1)
    end = today
    return start, end
