#!/usr/bin/env python3
"""
将 zh-cn/zh.txt 与中文本地化补丁应用到 Smooth 源码中（零第三方依赖，不调用任何外部翻译 API）。
用法：python zh-cn/apply_zh.py [--src .] [--dict zh-cn/zh.txt] [--missing-out missing.txt]
"""

import argparse
import re
from pathlib import Path


def parse_kv(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    if not path.exists():
        return data
    for line in path.read_text(encoding="utf-8").splitlines():
        if " = " in line and not line.lstrip().startswith("#"):
            k, v = line.split(" = ", 1)
            data[k] = v
    return data


def patch_file(path: Path, replacements: list[tuple[str, str]], label: str):
    if not path.exists():
        print(f"[警告] 未找到文件: {path}")
        return
    text = path.read_text(encoding="utf-8")
    for pattern, repl in replacements:
        text, n = re.subn(pattern, repl, text)
        if n == 0:
            print(f"[警告] {label} 未匹配到规则: {pattern}")
    path.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Apply Simplified Chinese localization to Smooth")
    parser.add_argument("--src", type=Path, default=Path("."), help="Smooth 源码根目录")
    parser.add_argument("--dict", type=Path, default=Path("zh-cn/zh.txt"), help="中文词库文件路径")
    parser.add_argument("--missing-out", type=Path, default=None, help="将上游新增但未翻译的词条输出到此文件")
    args = parser.parse_args()

    src: Path = args.src
    pl_file = src / "crates/core/src/pl.txt"
    upstream_keys = list(parse_kv(pl_file).keys())
    zh_map = parse_kv(args.dict)

    missing = [k for k in upstream_keys if k not in zh_map or not zh_map[k].strip()]
    print(f"上游总词条: {len(upstream_keys)} | 已汉化: {len(upstream_keys) - len(missing)} | 待补译: {len(missing)}")

    if args.missing_out:
        if missing:
            args.missing_out.write_text("\n".join(f"{k} = " for k in missing) + "\n", encoding="utf-8")
        elif args.missing_out.exists():
            args.missing_out.unlink()

    # 1. 将中文词库写入 pl.txt（未翻译的新增词条自动回退英文原文）
    pl_lines = [f"{k} = {zh_map.get(k, k) or k}" for k in upstream_keys]
    pl_file.write_text("\n".join(pl_lines) + "\n", encoding="utf-8")

    # 2. 替换 i18n.rs 中的月份、星期与长日期格式
    patch_file(
        src / "crates/core/src/i18n.rs",
        [
            (
                r'const MONTHS_PL: \[&str; 12\] = \[.*?\];',
                'const MONTHS_PL: [&str; 12] = ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"];',
            ),
            (
                r'const MONTHS_PL_NOM: \[&str; 12\] = \[.*?\];',
                'const MONTHS_PL_NOM: [&str; 12] = ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"];',
            ),
            (
                r'const DAYS_PL: \[&str; 7\] = \[.*?\];',
                'const DAYS_PL: [&str; 7] = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"];',
            ),
            (
                r'const SHORT_PL: \[&str; 7\] = \[.*?\];',
                'const SHORT_PL: [&str; 7] = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"];',
            ),
            (
                r'format!\("\{\}, \{\} \{\}", weekday\(d\.weekday\(\)\), d\.d, MONTHS_PL\[i\]\)',
                'format!("{}年{}月{}日 {}", d.y, d.m, d.d, weekday(d.weekday()))',
            ),
        ],
        "i18n.rs",
    )

    # 3. 中文 Windows 自动识别为简体中文
    patch_file(
        src / "crates/platform/src/util.rs",
        [
            (
                r'== 0x15 \|\| text\(&lang\)\.starts_with\("pl"\)',
                '== 0x04 || text(&lang).starts_with("zh")',
            ),
        ],
        "util.rs",
    )

    # 4. 天气城市搜索接口切为中文
    patch_file(
        src / "crates/shell/src/jobs.rs",
        [
            (
                r'if smooth_core::i18n::polish\(\) \{ "pl" \} else \{ "en" \}',
                'if smooth_core::i18n::polish() { "zh" } else { "en" }',
            ),
        ],
        "jobs.rs",
    )

    # 5. 设置页语言名称 + 复数量词中文化
    patch_file(
        src / "crates/shell/src/views/settings.rs",
        [
            (r'"Polski" => Lang::Pl', '"简体中文" => Lang::Pl'),
            (
                r'\["konto z limitami", "konta z limitami", "kont z limitami"\]',
                '["个有额度的账户", "个有额度的账户", "个有额度的账户"]',
            ),
        ],
        "settings.rs",
    )

    # 6. 任务栏短日期与复数量词中文化
    patch_file(
        src / "crates/shell/src/views/bar.rs",
        [
            (
                r'format!\("\{\} \{\}", weekday_short\(day\.weekday\(\)\), day\.d\)',
                'if smooth_core::i18n::polish() { format!("{}日 {}", day.d, weekday_short(day.weekday())) } else { format!("{} {}", weekday_short(day.weekday()), day.d) }',
            ),
            (r'\["okno", "okna", "okien"\]', '["个窗口", "个窗口", "个窗口"]'),
            (
                r'\["agent czeka na Ciebie", "agenci czekają na Ciebie", "agentów czeka na Ciebie"\]',
                '["个智能体在等你", "个智能体在等你", "个智能体在等你"]',
            ),
            (
                r'\["agent pracuje", "agenci pracują", "agentów pracuje"\]',
                '["个智能体工作中", "个智能体工作中", "个智能体工作中"]',
            ),
        ],
        "bar.rs",
    )

    # 7. 主面板日历标题与天数复数中文化
    patch_file(
        src / "crates/shell/src/views/home.rs",
        [
            (
                r'format!\("\{\} \{\}", month\(st\.day\.m\), st\.day\.y\)',
                'if smooth_core::i18n::polish() { format!("{}年{}", st.day.y, month(st.day.m)) } else { format!("{} {}", month(st.day.m), st.day.y) }',
            ),
            (r'\["dzień", "dni", "dni"\]', '["天", "天", "天"]'),
        ],
        "home.rs",
    )

    # 8. 剪贴板与小组件复数量词中文化
    patch_file(
        src / "crates/shell/src/views/clips.rs",
        [
            (r'\["rzecz", "rzeczy", "rzeczy"\]', '["项", "项", "项"]'),
            (r'\["znak", "znaki", "znaków"\]', '["个字符", "个字符", "个字符"]'),
        ],
        "clips.rs",
    )
    patch_file(
        src / "crates/shell/src/views/widgets.rs",
        [
            (
                r'\["reset do wykorzystania", "resety do wykorzystania", "resetów do wykorzystania"\]',
                '["次重置可用", "次重置可用", "次重置可用"]',
            ),
        ],
        "widgets.rs",
    )

    print("汉化补丁全部应用完成。")


if __name__ == "__main__":
    main()
