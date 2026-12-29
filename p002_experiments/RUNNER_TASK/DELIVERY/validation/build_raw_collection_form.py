from __future__ import annotations

from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "templates" / "RAW_COLLECTION_FORM.xlsx"
GUIDE = ROOT / "docs" / "RAW_COLLECTION_GUIDE.md"
GREEN = "206354"
ORANGE = "C66A38"
BLUE = "42717E"
PALE = "E8F0EB"
LIGHT_BLUE = "EAF2F4"
LIGHT_ORANGE = "F6EBE2"
WHITE = "FCFCF9"
GREY = "66716D"

META: dict[str, tuple[str, str, str]] = {
    "record_id": ("记录 ID", "文本", "每条文件记录唯一；建议 source 缩写＋序号"),
    "subject_id": ("用户 ID", "文本", "去标识用户主键，不写姓名"),
    "session_id": ("开跑会话 ID", "文本", "一次开跑计划／会话"),
    "activity_id": ("活动 ID", "文本", "与 TCX／FIT／流数据一致"),
    "race_id": ("赛事 ID", "文本", "与证书、官方路线和赛事 TCX 一致"),
    "session_mode": ("跑法", "free_run|planned_route|race", "自由跑／规划路线／正式比赛"),
    "collection_priority": ("收集优先级", "P0|P1|P2|P3|P4", "按项目优先级表"),
    "source_file": ("原始文件名", "文件名或相对路径", "保留原始文件，不覆盖"),
    "file_type": ("文件类型", "TCX|FIT|GPX|CSV|JSON|PNG|PDF|URL", "原始格式"),
    "source_url": ("来源 URL", "https://…", "官方网页地址；无则空"),
    "source_title": ("来源标题", "文本", "官方页面／证书标题"),
    "source_accessed_at": ("获取时间", "ISO 8601 带时区", "例如 2026-12-28T10:00:00+08:00"),
    "file_sha256": ("文件 SHA-256", "64 位十六进制", "用于文件完整性校验"),
    "data_version": ("数据版本", "文本", "来源或清洗版本"),
    "available_time": ("可用时间", "ISO 8601 带时区", "只有 available_time <= prediction_time 才能入模"),
    "availability_time": ("可用时间", "ISO 8601 带时区", "日级数据何时可用于预测"),
    "sport": ("运动类型", "Running|Biking|Other", "保持设备原值并补充映射"),
    "start_time_utc": ("开始时间", "ISO 8601 UTC", "例如 2026-12-28T01:00:00Z"),
    "start_utc": ("开始时间", "ISO 8601 UTC", "活动开始时刻"),
    "timezone": ("原始时区", "IANA 时区或 UTC 偏移", "例如 Asia/Hong_Kong 或 +08:00"),
    "duration_sec": ("时长", "秒，整数", "不用 hh:mm:ss 字符串"),
    "distance_m": ("距离", "米，数值", "不使用公里字符串"),
    "official_distance_km": ("官方距离", "公里，数值", "证书／官方标称距离"),
    "net_time_sec": ("净成绩", "秒，整数", "官方净计时，不与设备用时混写"),
    "gun_time_sec": ("枪声成绩", "秒，整数", "无则留空"),
    "plan_version": ("目标版本", "正整数", "每次改目标递增，不回写旧版本"),
    "has_gps": ("有 GPS", "true|false", "是否存在轨迹"),
    "has_hr": ("有心率", "true|false", "是否存在心率序列"),
    "has_altitude": ("有海拔", "true|false", "是否存在海拔"),
    "has_laps": ("有 Lap", "true|false", "是否存在分段"),
    "sample_rate_hz": ("采样率", "Hz，数值", "设备采样频率"),
    "device_id": ("设备 ID", "文本", "去标识设备编号"),
    "device_firmware": ("设备固件", "文本", "便于跨设备质量分析"),
    "consent_functional": ("功能使用授权", "true|false", "是否允许产品功能使用"),
    "consent_model_training": ("训练授权", "true|false", "是否允许模型训练／评估"),
    "privacy_level": ("隐私级别", "private|restricted|research_only|shareable", "按项目治理规则"),
    "label_status": ("标签状态", "confirmed|unconfirmed|rejected", "仅 confirmed 进入监督训练"),
    "quality_status": ("质量状态", "pass|warn|fail|unreviewed", "异常保留并说明"),
    "match_confidence": ("匹配置信度", "high|medium|low|unconfirmed", "赛事—TCX 匹配确认"),
    "notes": ("备注", "文本", "异常、缺失原因、人工核对说明"),
    "profile_version": ("档案版本", "正整数", "每次档案变更递增"),
    "valid_from": ("生效时间", "ISO 8601 带时区", "该档案版本何时生效"),
    "birth_date": ("出生日期", "YYYY-MM-DD", "允许留空；不要用演示年龄替代"),
    "sex": ("性别", "female|male|other|unknown", "允许 unknown"),
    "height_cm": ("身高", "厘米，数值", "允许留空"),
    "weight_kg": ("体重", "公斤，数值", "允许留空"),
    "sports": ("运动项目", "文本／分号分隔", "例如 running;trail;cycling"),
    "primary_sports": ("主要运动", "文本／分号分隔", "主运动项目"),
    "experience": ("运动经验", "文本或年限", "例如 3 years；不使用固定类别猜测"),
    "weekly_freq": ("每周频率", "次／周，数值", "训练频率"),
    "weekly_hours": ("每周时长", "小时，数值", "训练小时数"),
    "rhr_bpm": ("静息心率", "bpm，整数", "需配测量时间与来源"),
    "rhr_source": ("静息心率来源", "device|manual|clinical|unknown", "设备／手动／医疗／未知"),
    "rhr_measured_at": ("静息测量时间", "ISO 8601 带时区", "没有测量时间则不可按实时特征使用"),
    "cvd_flag": ("心血管风险标记", "true|false|unknown", "问卷安全筛查；不由模型猜测"),
    "meds_flag": ("相关用药标记", "true|false|unknown", "用户主动提供"),
    "safety_confirmed_at": ("安全确认时间", "ISO 8601 带时区", "安全筛查完成时刻"),
    "illness_flag": ("疾病标记", "true|false|unknown", "仅用户主动标记"),
    "injury_flag": ("伤病标记", "true|false|unknown", "仅用户主动标记"),
    "RPE": ("主观用力程度", "0–10", "主观评分，不转换为医学结论"),
    "sleep_quality": ("睡眠质量", "文本或项目约定等级", "保持原始量表并注明版本"),
    "event_name": ("赛事名称", "文本", "官方名称"),
    "event_type": ("项目类型", "road_full_marathon|road_half_marathon|trail|other", "不同项目分开建队列"),
    "race_family": ("赛事族", "road|trail|other", "公路／越野等"),
    "race_start_local": ("当地开赛时间", "ISO 8601 带时区", "必须同时保留 timezone"),
    "date": ("日期／时间", "ISO 8601 带时区", "代码适配器要求 ISO 8601"),
    "distance_certificate_km": ("证书距离", "公里，数值", "与 distance_km 同义时保留一致"),
    "distance_km": ("距离", "公里，数值", "代码适配器使用"),
    "official_pace_sec_km": ("官方配速", "秒／公里，公式", "net_time_sec ÷ distance_km"),
    "source_image": ("证书图片", "文件名或相对路径", "原始图片／PDF"),
    "date_status": ("日期状态", "confirmed|unconfirmed|rejected", "日期是否确认"),
    "match_activity_id": ("匹配活动 ID", "文本", "与该赛事对应的 TCX 活动"),
    "lap_index": ("Lap 序号", "从 1 连续递增", "代码适配器强制检查"),
    "lap_time_sec": ("Lap 时长", "秒，数值", "不使用整场平均替代"),
    "lap_distance_km": ("Lap 距离", "公里，数值", "代码适配器使用"),
    "avg_hr": ("平均心率", "bpm，数值", "缺失留空，不补零"),
    "lap_distance_m": ("Lap 距离", "米，公式", "lap_distance_km × 1000"),
    "avg_pace_sec_km": ("平均配速", "秒／公里，公式", "lap_time_sec ÷ lap_distance_km"),
    "lap_id": ("Lap ID", "文本", "与原始 Lap 对应"),
    "lap_start_utc": ("Lap 开始", "ISO 8601 UTC", "分段开始时刻"),
    "timestamp_utc": ("时间戳", "ISO 8601 UTC", "原始点时刻；样本序号不能代替时间"),
    "sample_seq": ("样本序号", "正整数", "同一 activity 内顺序"),
    "latitude": ("纬度", "十进制度数", "WGS84；非法值留空并标记"),
    "longitude": ("经度", "十进制度数", "WGS84；非法值留空并标记"),
    "speed_mps": ("速度", "米／秒，数值", "不使用 mph"),
    "hr_bpm": ("心率", "bpm，整数", "无效／断连留空并标质量"),
    "altitude_m": ("海拔", "米，数值", "无则留空"),
    "cadence": ("步频", "步／分钟，数值", "保持设备定义"),
    "time_gap_sec": ("时间间隔异常", "秒，非负数", "与上一有效点时间差"),
    "distance_jump_m": ("距离跳变", "米，数值", "异常距离增量"),
    "hr_valid": ("心率有效", "true|false", "无效心率单独标记"),
    "imputation_flag": ("插值标记", "true|false", "禁止用未来点插值当前预测"),
    "created_at": ("创建时间", "ISO 8601 带时区", "目标／检查点创建时刻"),
    "updated_at": ("修改时间", "ISO 8601 带时区", "目标最后修改时刻"),
    "goal_type": ("目标类型", "distance|duration|pace|route|checkpoint|intensity|none", "用户目标类别"),
    "goal_mode": ("目标模式", "none|distance|duration|pace|route|checkpoint|intensity", "可在运动中改变并递增版本"),
    "target_duration_sec": ("目标时长", "秒，数值", "无则留空"),
    "target_distance_m": ("目标距离", "米，数值", "全马 42195；其他按实际目标"),
    "target_T_sec": ("目标总时间", "秒，数值", "F03 使用；不是实际完赛 Label"),
    "target_finish_elapsed_sec": ("目标完成用时", "秒，数值", "用于 plan_buffer"),
    "target_pace_sec_km": ("目标配速", "秒／公里，公式", "target_T_sec ÷ (target_distance_m ÷ 1000)"),
    "route_id": ("路线 ID", "文本", "无预设路线可留空"),
    "plan_status": ("计划状态", "draft|active|completed|abandoned", "当前计划状态"),
    "checkpoint_id": ("检查点 ID", "文本", "同一计划版本内唯一"),
    "checkpoint_type": ("检查点类型", "user_defined|user_ad_hoc|official_timed|official_cutoff|aid_stop", "临时／官方／补给点"),
    "checkpoint_origin": ("检查点来源", "preplanned|live_user|live_gps_drop|official", "预设／临时地图点／官方"),
    "active_from": ("生效时间", "ISO 8601 带时区", "该检查点版本生效时刻"),
    "active_to": ("失效时间", "ISO 8601 带时区", "未完成可留空"),
    "position_source": ("位置来源", "official|map_click|current_gps|manual_distance|unknown", "位置不明确时仅用于强度分段"),
    "target_elapsed_sec": ("目标到点用时", "秒，数值", "用于用户计划余量"),
    "target_intensity": ("目标强度", "文本或项目区间", "如 easy／HR 区间；不要伪装医学阈值"),
    "cutoff_elapsed_sec": ("官方关门用时", "秒，数值", "仅官方规则用于 cutoff_buffer"),
    "rule_source": ("规则来源", "URL／文件名", "官方规则出处"),
    "rule_status": ("规则状态", "confirmed|unconfirmed|rejected", "未确认不得冒充官方"),
    "course_id": ("赛道 ID", "文本", "通常与 race_id 对应"),
    "segment_id": ("赛道段 ID", "文本", "路线分段唯一"),
    "record_kind": ("记录类型", "course_segment|checkpoint_rule", "赛道段／检查点规则"),
    "start_distance_m": ("段起点距离", "米，数值", "赛道段起点"),
    "end_distance_m": ("段终点距离", "米，数值", "赛道段终点"),
    "segment_distance_m": ("段长度", "米，公式", "end_distance_m − start_distance_m"),
    "geometry_ref": ("几何引用", "GPX 路径＋片段 ID", "无完整 GPX 不得伪造"),
    "grade_pct": ("坡度", "百分比，数值", "有可靠来源时填写"),
    "climb_m": ("爬升", "米，数值", "该段累计爬升"),
    "descent_m": ("下降", "米，数值", "该段累计下降"),
    "surface_type": ("路面", "road|trail|track|treadmill|unknown", "路跑／越野等"),
    "technical_grade": ("技术等级", "文本", "官方技术路面等级；无则空"),
    "aid_location": ("补给位置", "文本／公里点", "补给站位置"),
    "sleep_start": ("睡眠开始", "ISO 8601 带时区", "睡眠开始时刻"),
    "sleep_end_time": ("睡眠结束／起床", "ISO 8601 带时区", "当天未结束汇总不可用于实时预测"),
    "sleep_duration_min": ("睡眠时长", "分钟，数值", "不是卧床时长时请备注"),
    "night_rmssd_median": ("夜间 RMSSD 中位数", "毫秒，数值", "HRV 指标；设备来源必填"),
    "rhr_median": ("静息心率中位数", "bpm，数值", "日级静息心率"),
    "hrv_ms": ("HRV", "毫秒，数值", "注明指标与设备，不混用 RMSSD 等其他定义"),
    "steps_actual": ("日步数", "步，整数", "当天未结束不可作为实时特征"),
    "stress_mean": ("压力均值", "设备原始量表", "保留设备与量表版本"),
    "body_temp_mean": ("体温均值", "摄氏度，数值", "无则空"),
    "valid_time": ("有效时间", "ISO 8601 带时区", "环境记录生效时刻"),
    "temperature_c": ("温度", "摄氏度，数值", "不默认常温"),
    "humidity_pct": ("湿度", "百分比，数值", "0–100"),
    "wind_mps": ("风速", "米／秒，数值", "不默认无风"),
    "precipitation": ("降水", "毫米或原文", "保留来源单位并备注"),
    "heat_index": ("热指数", "摄氏度，数值", "保留计算方法来源"),
    "source": ("来源", "URL／设备／文件名", "环境／结果等来源"),
    "minutes_since_end": ("结束后分钟", "分钟，非负数", "从明确运动结束点计算"),
    "activity_code": ("活动编码", "quiet_recovery|walking|exercise|unknown", "安静恢复／步行／再锻炼／未知"),
    "quiet_flag": ("安静恢复标记", "true|false", "再锻炼不能冒充安静恢复"),
    "next_exercise_time": ("下次运动时间", "ISO 8601 带时区", "用于截断恢复段"),
    "device_end_reason": ("设备结束原因", "user_stop|battery|device_error|planned_end|unknown", "设备停止不等于恢复完成"),
    "request_id": ("导航请求 ID", "文本", "一次目标导航请求"),
    "request_type": ("请求类型", "remaining_time|milestone_eta|required_pace|hr_constraint|feasible_pace|max_distance", "按目标问题分类"),
    "prediction_time": ("预测截点", "ISO 8601 带时区", "只能使用此前信息"),
    "current_distance_m": ("当前距离", "米，数值", "预测时已经完成的距离"),
    "elapsed_sec": ("已用时间", "秒，数值", "预测时已用时间"),
    "current_pace_sec_km": ("当前配速", "秒／公里，数值", "预测时最近有效配速"),
    "current_hr_bpm": ("当前心率", "bpm，整数", "预测时最近有效心率"),
    "target_pace_range": ("目标配速区间", "秒／公里，文本", "例如 330-360"),
    "hr_reference_lo": ("心率参考下限", "bpm，整数", "个体参考区间，不是医学阈值"),
    "hr_reference_hi": ("心率参考上限", "bpm，整数", "个体参考上限，不是医学危险阈值"),
    "quality_flags": ("质量标记", "分号分隔", "如 gps_weak;hr_dropout"),
    "row_type": ("行用途", "EXAMPLE|INPUT", "EXAMPLE 为虚构示例；INPUT 为数据录入行"),
}

SHEETS: dict[str, dict[str, Any]] = {
    "manifest": {
        "status": "部分", "purpose": "每个原始文件／活动／赛事／会话一行，负责关联、来源、版本和授权。",
        "fields": ["record_id", "subject_id", "session_id", "activity_id", "race_id", "session_mode", "collection_priority", "source_file", "file_type", "source_url", "source_title", "source_accessed_at", "file_sha256", "data_version", "available_time", "sport", "start_time_utc", "timezone", "duration_sec", "distance_m", "official_distance_km", "net_time_sec", "gun_time_sec", "plan_version", "has_gps", "has_hr", "has_altitude", "has_laps", "sample_rate_hz", "device_id", "device_firmware", "consent_functional", "consent_model_training", "privacy_level", "label_status", "quality_status", "match_confidence", "notes"],
        "required": ["record_id", "subject_id", "source_file", "file_type", "available_time", "timezone", "consent_functional", "consent_model_training", "privacy_level", "quality_status"],
        "example": {"record_id": "EXAMPLE_RECORD_001", "subject_id": "EXAMPLE_SUBJECT", "session_id": "EXAMPLE_SESSION", "activity_id": "EXAMPLE_ACTIVITY_001", "race_id": "EXAMPLE_RACE_001", "session_mode": "race", "collection_priority": "P1", "source_file": "activities/EXAMPLE_ACTIVITY_001.tcx", "file_type": "TCX", "source_accessed_at": "2026-12-28T10:00:00+08:00", "data_version": "v1", "available_time": "2026-12-28T10:00:00+08:00", "sport": "Running", "start_time_utc": "2026-12-28T01:00:00Z", "timezone": "Asia/Hong_Kong", "duration_sec": 3600, "distance_m": 10000, "official_distance_km": 10, "net_time_sec": 3600, "plan_version": 1, "has_gps": True, "has_hr": True, "has_altitude": True, "has_laps": True, "sample_rate_hz": 1, "device_id": "EXAMPLE_DEVICE", "consent_functional": True, "consent_model_training": True, "privacy_level": "private", "label_status": "confirmed", "quality_status": "pass", "match_confidence": "high", "notes": "虚构示例，不是真实用户"},
    },
    "athlete_profile": {
        "status": "部分", "purpose": "一行一个用户档案版本；人口学和安全信息必须由用户确认。",
        "fields": ["subject_id", "profile_version", "valid_from", "birth_date", "sex", "height_cm", "weight_kg", "sports", "primary_sports", "experience", "weekly_freq", "weekly_hours", "rhr_bpm", "rhr_source", "rhr_measured_at", "cvd_flag", "meds_flag", "safety_confirmed_at", "illness_flag", "injury_flag", "RPE", "sleep_quality", "timezone", "consent_functional", "consent_model_training", "privacy_level", "notes"],
        "required": ["subject_id", "profile_version", "valid_from", "timezone", "consent_functional", "consent_model_training", "privacy_level"],
        "example": {"subject_id": "EXAMPLE_SUBJECT", "profile_version": 1, "valid_from": "2026-01-01T00:00:00+08:00", "birth_date": "1990-01-01", "sex": "unknown", "height_cm": 170, "weight_kg": 65, "sports": "running", "primary_sports": "running", "experience": "3 years", "weekly_freq": 3, "weekly_hours": 4, "rhr_bpm": 55, "rhr_source": "manual", "rhr_measured_at": "2026-12-27T07:00:00+08:00", "cvd_flag": "unknown", "meds_flag": "unknown", "safety_confirmed_at": "2026-12-27T07:00:00+08:00", "illness_flag": "unknown", "injury_flag": "unknown", "RPE": 3, "sleep_quality": "good", "timezone": "Asia/Hong_Kong", "consent_functional": True, "consent_model_training": True, "privacy_level": "private", "notes": "虚构示例"},
    },
    "race_labels": {
        "status": "部分", "purpose": "一行一场正式比赛；前六列保持代码最小接口，官方净成绩与真实分段分开保存。",
        "fields": ["race_id", "event_type", "date", "net_time_sec", "distance_km", "official_pace_sec_km", "event_name", "race_family", "race_start_local", "timezone", "distance_certificate_km", "gun_time_sec", "source_image", "source_url", "label_status", "date_status", "match_activity_id", "match_confidence", "notes"],
        "required": ["race_id", "event_type", "date", "net_time_sec", "distance_km", "label_status"],
        "example": {"race_id": "EXAMPLE_RACE_001", "event_type": "road_half_marathon", "date": "2026-12-06T08:00:00+08:00", "net_time_sec": 5400, "distance_km": 21.0975, "event_name": "示例半程马拉松", "race_family": "road", "race_start_local": "2026-12-06T08:00:00+08:00", "timezone": "Asia/Hong_Kong", "distance_certificate_km": 21.0975, "gun_time_sec": 5405, "source_image": "races/EXAMPLE_RACE_001/certificate.pdf", "source_url": "https://example.invalid/race/EXAMPLE_RACE_001", "label_status": "confirmed", "date_status": "confirmed", "match_activity_id": "EXAMPLE_ACTIVITY_001", "match_confidence": "high", "notes": "虚构示例；URL 仅作格式演示"},
        "formulas": {"official_pace_sec_km": lambda r, c: f"=IFERROR({c['net_time_sec']}{r}/{c['distance_km']}{r},\"\")"},
    },
    "activity_laps": {
        "status": "已有历史／部分实时", "purpose": "一行一个活动 Lap；前七列保持代码最小接口，lap_index 必须从 1 连续递增。",
        "fields": ["activity_id", "event_type", "date", "lap_index", "lap_time_sec", "lap_distance_km", "avg_hr", "lap_distance_m", "avg_pace_sec_km", "lap_id", "lap_start_utc", "notes"],
        "required": ["activity_id", "event_type", "date", "lap_index", "lap_time_sec", "lap_distance_km"],
        "example": {"activity_id": "EXAMPLE_ACTIVITY_001", "event_type": "road_half_marathon", "date": "2026-12-06T08:00:00+08:00", "lap_index": 1, "lap_time_sec": 300, "lap_distance_km": 1, "avg_hr": 145, "lap_id": "lap_1", "lap_start_utc": "2026-12-06T00:00:00Z", "notes": "虚构示例"},
        "formulas": {
            "lap_distance_m": lambda r, c: f"=IF({c['lap_distance_km']}{r}=\"\",\"\",{c['lap_distance_km']}{r}*1000)",
            "avg_pace_sec_km": lambda r, c: f"=IFERROR({c['lap_time_sec']}{r}/{c['lap_distance_km']}{r},\"\")",
        },
    },
    "activity_stream": {
        "status": "部分", "purpose": "一行一个原始 Trackpoint／固定网格点；时间戳、GPS、心率与质量标记不得只用平均值替代。",
        "fields": ["activity_id", "timestamp_utc", "sample_seq", "latitude", "longitude", "distance_m", "speed_mps", "hr_bpm", "altitude_m", "cadence", "lap_id", "device_id", "time_gap_sec", "distance_jump_m", "hr_valid", "imputation_flag", "notes"],
        "required": ["activity_id", "timestamp_utc", "sample_seq", "distance_m", "hr_valid", "imputation_flag"],
        "example": {"activity_id": "EXAMPLE_ACTIVITY_001", "timestamp_utc": "2026-12-06T00:00:01Z", "sample_seq": 1, "latitude": 22.5431, "longitude": 114.0579, "distance_m": 0, "speed_mps": 2.8, "hr_bpm": 130, "altitude_m": 20, "cadence": 170, "lap_id": "lap_1", "device_id": "EXAMPLE_DEVICE", "time_gap_sec": 1, "distance_jump_m": 0, "hr_valid": True, "imputation_flag": False, "notes": "虚构示例坐标，仅作格式演示"},
    },
    "session_plan": {
        "status": "部分", "purpose": "一行一次开跑计划版本；自由跑、路线跑和比赛都使用，目标变化必须递增 plan_version。",
        "fields": ["session_id", "subject_id", "session_mode", "created_at", "updated_at", "plan_version", "goal_type", "goal_mode", "target_duration_sec", "target_distance_m", "target_T_sec", "target_finish_elapsed_sec", "target_pace_sec_km", "route_id", "race_id", "plan_status", "notes"],
        "required": ["session_id", "subject_id", "session_mode", "created_at", "updated_at", "plan_version", "goal_type", "goal_mode", "plan_status"],
        "example": {"session_id": "EXAMPLE_SESSION", "subject_id": "EXAMPLE_SUBJECT", "session_mode": "planned_route", "created_at": "2026-12-28T07:00:00+08:00", "updated_at": "2026-12-28T07:00:00+08:00", "plan_version": 1, "goal_type": "route", "goal_mode": "route", "target_duration_sec": 3600, "target_distance_m": 10000, "target_T_sec": 3600, "target_finish_elapsed_sec": 3600, "route_id": "EXAMPLE_ROUTE_001", "race_id": "", "plan_status": "active", "notes": "虚构示例"},
        "formulas": {"target_pace_sec_km": lambda r, c: f"=IFERROR({c['target_T_sec']}{r}/({c['target_distance_m']}{r}/1000),\"\")"},
    },
    "route_checkpoints": {
        "status": "部分", "purpose": "一行一个用户或官方检查点；临时地图点和官方关门点必须使用不同语义。",
        "fields": ["route_id", "checkpoint_id", "checkpoint_type", "checkpoint_origin", "plan_version", "created_at", "active_from", "active_to", "distance_km", "latitude", "longitude", "position_source", "target_elapsed_sec", "target_intensity", "cutoff_elapsed_sec", "rule_source", "rule_status", "notes"],
        "required": ["route_id", "checkpoint_id", "checkpoint_type", "checkpoint_origin", "plan_version", "created_at", "active_from", "position_source", "rule_status"],
        "example": {"route_id": "EXAMPLE_ROUTE_001", "checkpoint_id": "cp_5k", "checkpoint_type": "user_defined", "checkpoint_origin": "preplanned", "plan_version": 1, "created_at": "2026-12-28T07:00:00+08:00", "active_from": "2026-12-28T07:00:00+08:00", "active_to": "", "distance_km": 5, "latitude": 22.5431, "longitude": 114.0579, "position_source": "map_click", "target_elapsed_sec": 1800, "target_intensity": "easy", "cutoff_elapsed_sec": "", "rule_source": "user_plan", "rule_status": "confirmed", "notes": "用户自设点，不计算官方 cutoff_buffer"},
    },
    "course_rules": {
        "status": "GPX 缺失／规则部分", "purpose": "合并赛道段和检查点规则；record_kind 区分，完整几何只能来自官方 GPX 等可靠来源。",
        "fields": ["record_kind", "course_id", "segment_id", "race_id", "checkpoint_id", "start_distance_m", "end_distance_m", "segment_distance_m", "distance_km", "geometry_ref", "grade_pct", "climb_m", "descent_m", "surface_type", "technical_grade", "cutoff_elapsed_sec", "aid_location", "rule_source", "rule_status", "notes"],
        "required": ["record_kind", "course_id", "race_id", "rule_status"],
        "example": {"record_kind": "checkpoint_rule", "course_id": "EXAMPLE_COURSE_001", "segment_id": "", "race_id": "EXAMPLE_RACE_001", "checkpoint_id": "cp_5k", "start_distance_m": "", "end_distance_m": "", "distance_km": 5, "geometry_ref": "", "grade_pct": "", "climb_m": "", "descent_m": "", "surface_type": "road", "technical_grade": "", "cutoff_elapsed_sec": 3600, "aid_location": "5 km aid", "rule_source": "https://example.invalid/rules", "rule_status": "confirmed", "notes": "虚构示例；segment_distance_m 对规则行留空"},
        "formulas": {"segment_distance_m": lambda r, c: f"=IF(OR({c['start_distance_m']}{r}=\"\",{c['end_distance_m']}{r}=\"\"),\"\",{c['end_distance_m']}{r}-{c['start_distance_m']}{r})"},
    },
    "daily_context": {
        "status": "部分／多项缺失", "purpose": "一行一个用户日；睡眠、RHR、HRV、RPE 与日级背景只能使用已结束且当时可用的数据。",
        "fields": ["subject_id", "date", "sleep_start", "sleep_end_time", "sleep_duration_min", "night_rmssd_median", "rhr_median", "rhr_measured_at", "hrv_ms", "steps_actual", "stress_mean", "body_temp_mean", "RPE", "illness_flag", "injury_flag", "availability_time", "notes"],
        "required": ["subject_id", "date", "availability_time"],
        "example": {"subject_id": "EXAMPLE_SUBJECT", "date": "2026-12-27", "sleep_start": "2026-12-26T23:00:00+08:00", "sleep_end_time": "2026-12-27T07:00:00+08:00", "sleep_duration_min": 480, "night_rmssd_median": 42, "rhr_median": 55, "rhr_measured_at": "2026-12-27T07:00:00+08:00", "hrv_ms": 42, "steps_actual": 8000, "stress_mean": 30, "body_temp_mean": 36.5, "RPE": 3, "illness_flag": False, "injury_flag": False, "availability_time": "2026-12-27T08:00:00+08:00", "notes": "虚构示例"},
    },
    "segment_environment": {
        "status": "缺失／后补", "purpose": "一行一个赛道段×时间窗；天气和环境只用于有来源的分析，不默认常温无风。",
        "fields": ["course_id", "segment_id", "valid_time", "temperature_c", "humidity_pct", "wind_mps", "precipitation", "heat_index", "source", "notes"],
        "required": ["course_id", "segment_id", "valid_time", "source"],
        "example": {"course_id": "EXAMPLE_COURSE_001", "segment_id": "segment_001", "valid_time": "2026-12-06T08:00:00+08:00", "temperature_c": 22, "humidity_pct": 70, "wind_mps": 3, "precipitation": 0, "heat_index": 24, "source": "https://example.invalid/weather", "notes": "虚构示例"},
    },
    "recovery_stream": {
        "status": "缺失", "purpose": "一行一个结束后恢复点；至少 30 分钟，必须区分安静恢复、再锻炼和设备停止。",
        "fields": ["activity_id", "timestamp_utc", "minutes_since_end", "hr_bpm", "activity_code", "quiet_flag", "next_exercise_time", "device_end_reason", "notes"],
        "required": ["activity_id", "timestamp_utc", "minutes_since_end", "hr_bpm", "activity_code", "quiet_flag", "device_end_reason"],
        "example": {"activity_id": "EXAMPLE_ACTIVITY_001", "timestamp_utc": "2026-12-06T10:00:00Z", "minutes_since_end": 5, "hr_bpm": 105, "activity_code": "quiet_recovery", "quiet_flag": True, "next_exercise_time": "", "device_end_reason": "planned_end", "notes": "虚构示例；真实收集至少 30 分钟"},
    },
    "navigation_request": {
        "status": "部分", "purpose": "一行一个目标导航请求；当前状态、目标版本、心率参考约束和预测截点必须对齐。",
        "fields": ["request_id", "session_id", "plan_version", "request_type", "prediction_time", "current_distance_m", "elapsed_sec", "current_pace_sec_km", "current_hr_bpm", "target_distance_m", "target_finish_elapsed_sec", "target_duration_sec", "target_pace_range", "hr_reference_lo", "hr_reference_hi", "route_id", "checkpoint_id", "quality_flags", "notes"],
        "required": ["request_id", "session_id", "plan_version", "request_type", "prediction_time", "current_distance_m", "elapsed_sec", "current_pace_sec_km"],
        "example": {"request_id": "EXAMPLE_REQUEST_001", "session_id": "EXAMPLE_SESSION", "plan_version": 1, "request_type": "required_pace", "prediction_time": "2026-12-28T08:00:00+08:00", "current_distance_m": 5000, "elapsed_sec": 1800, "current_pace_sec_km": 360, "current_hr_bpm": 150, "target_distance_m": 10000, "target_finish_elapsed_sec": 3600, "target_duration_sec": 3600, "target_pace_range": "330-390", "hr_reference_lo": 130, "hr_reference_hi": 160, "route_id": "EXAMPLE_ROUTE_001", "checkpoint_id": "cp_5k", "quality_flags": "gps_weak", "notes": "心率仅为个体参考，不是医学危险阈值"},
    },
}

ENUMS = {
    "session_mode": ["free_run", "planned_route", "race"],
    "goal_type": ["none", "distance", "duration", "pace", "route", "checkpoint", "intensity"],
    "goal_mode": ["none", "distance", "duration", "pace", "route", "checkpoint", "intensity"],
    "checkpoint_type": ["user_defined", "user_ad_hoc", "official_timed", "official_cutoff", "aid_stop"],
    "checkpoint_origin": ["preplanned", "live_user", "live_gps_drop", "official"],
    "record_kind": ["course_segment", "checkpoint_rule"],
    "activity_code": ["quiet_recovery", "walking", "exercise", "unknown"],
    "request_type": ["remaining_time", "milestone_eta", "required_pace", "hr_constraint", "feasible_pace", "max_distance"],
    "row_type": ["EXAMPLE", "INPUT"],
}


def enum_for(field: str) -> list[str] | None:
    if field in ENUMS:
        return ENUMS[field]
    if field in {"has_gps", "has_hr", "has_altitude", "has_laps", "consent_functional", "consent_model_training", "hr_valid", "imputation_flag", "quiet_flag"}:
        return ["true", "false"]
    if field in {"cvd_flag", "meds_flag", "illness_flag", "injury_flag", "sex"}:
        return ["true", "false", "unknown"] if field != "sex" else ["female", "male", "other", "unknown"]
    if field in {"label_status", "date_status", "rule_status"}:
        return ["confirmed", "unconfirmed", "rejected"]
    if field == "quality_status":
        return ["pass", "warn", "fail", "unreviewed"]
    if field == "match_confidence":
        return ["high", "medium", "low", "unconfirmed"]
    if field == "privacy_level":
        return ["private", "restricted", "research_only", "shareable"]
    if field == "collection_priority":
        return ["P0", "P1", "P2", "P3", "P4"]
    if field == "file_type":
        return ["TCX", "FIT", "GPX", "CSV", "JSON", "PNG", "PDF", "URL"]
    if field == "race_family":
        return ["road", "trail", "other"]
    if field == "surface_type":
        return ["road", "trail", "track", "treadmill", "unknown"]
    if field == "position_source":
        return ["official", "map_click", "current_gps", "manual_distance", "unknown"]
    if field == "plan_status":
        return ["draft", "active", "completed", "abandoned"]
    if field == "rhr_source":
        return ["device", "manual", "clinical", "unknown"]
    if field == "device_end_reason":
        return ["user_stop", "battery", "device_error", "planned_end", "unknown"]
    return None


def column_width(field: str) -> int:
    if field in {"notes", "source_url", "source", "rule_source", "source_image", "source_file", "geometry_ref", "source_title", "target_pace_range", "quality_flags"}:
        return 34
    if field in {"event_name", "experience", "aid_location", "position_source", "target_intensity", "technical_grade"}:
        return 26
    if field.endswith("_utc") or field.endswith("_at") or field in {"date", "race_start_local", "available_time", "availability_time", "valid_time", "active_from", "active_to", "created_at", "updated_at", "next_exercise_time", "prediction_time"}:
        return 27
    if field in {"event_type", "checkpoint_type", "checkpoint_origin", "request_type", "activity_code", "device_end_reason"}:
        return 23
    return max(14, min(22, len(field) + 4))


def add_data_sheet(wb: Workbook, name: str, spec: dict[str, Any]) -> None:
    ws = wb.create_sheet(name)
    fields = spec["fields"] + ["row_type"]
    ws.append(fields)
    example = dict(spec["example"])
    example["row_type"] = "EXAMPLE"
    ws.append([example.get(field, "") for field in fields])
    for _ in range(30):
        row = {field: "" for field in fields}
        row["row_type"] = "INPUT"
        ws.append([row[field] for field in fields])

    for col_index, field in enumerate(fields, 1):
        cell = ws.cell(1, col_index)
        cell.fill = PatternFill("solid", fgColor=GREEN if field in spec["required"] or field == "row_type" else BLUE)
        cell.font = Font(color="FFFFFF", bold=True, size=10)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.comment = Comment(META[field][2], "Kimi")
        ws.column_dimensions[get_column_letter(col_index)].width = column_width(field)
        for row in range(2, 33):
            ws.cell(row, col_index).alignment = Alignment(vertical="top", wrap_text=True)
        allowed = enum_for(field)
        if allowed:
            dv = DataValidation(type="list", formula1='"' + ",".join(allowed) + '"', allow_blank=True)
            dv.error = "请从下拉选项中选择"
            dv.errorTitle = "格式不匹配"
            dv.prompt = "请选择标准值；缺失请留空"
            dv.promptTitle = field
            ws.add_data_validation(dv)
            dv.add(f"{get_column_letter(col_index)}2:{get_column_letter(col_index)}32")
        if field in spec["required"]:
            for row in range(2, 33):
                ws.cell(row, col_index).fill = PatternFill("solid", fgColor=LIGHT_ORANGE if row == 2 else "FFF7E8")
        elif field != "row_type":
            for row in range(3, 33):
                ws.cell(row, col_index).fill = PatternFill("solid", fgColor=WHITE)

    for field, make_formula in spec.get("formulas", {}).items():
        col = get_column_letter(fields.index(field) + 1)
        columns = {name: get_column_letter(index + 1) for index, name in enumerate(fields)}
        for row in range(2, 33):
            ws[f"{col}{row}"] = make_formula(row, columns)
            ws[f"{col}{row}"].fill = PatternFill("solid", fgColor=PALE)
            ws[f"{col}{row}"].number_format = "0.00"

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(fields))}32"
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 36
    ws.row_dimensions[2].height = 44
    table = Table(displayName=f"tbl_{name}", ref=f"A1:{get_column_letter(len(fields))}32")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium4", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False)
    ws.add_table(table)
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def build_workbook() -> None:
    wb = Workbook()
    start = wb.active
    start.title = "START_HERE"
    start.sheet_view.showGridLines = False
    start.merge_cells("A1:H1")
    start.cell(row=1, column=1, value="跑者 Raw 数据收集工作簿｜字段与数据模板")
    start["A1"].font = Font(size=20, bold=True, color=GREEN)
    start.row_dimensions[1].height = 34
    rows = [
        ("用途", "只补缺口和新增活动；已有历史数据不用重复提供。EXAMPLE 行全部为虚构示例，不是实际用户数据。"),
        ("使用顺序", "先填 manifest 关联键，再按工作表补原始文件与序列。每行一个明确实体；原始 TCX／FIT／GPX 与表格一起提供。"),
        ("颜色", "浅橙色＝必填或条件必填；浅绿色＝公式列；白色＝可选或按情况填写；下拉列请选择标准值。"),
        ("缺失", "未知留空，不填 0、不填“正常”、不插值、不用平均值替代原始序列。EXAMPLE 行在正式导出前删除或过滤。"),
        ("时间", "日期时间统一 ISO 8601 并保留原始时区；时长用秒、距离用米／公里（按列名）、速度用米／秒、配速用秒／公里、心率用 bpm。"),
        ("隐私", "subject_id／device_id 去标识；功能使用与模型训练授权分开；健康数据走受控渠道，不在本表写姓名。"),
        ("配套说明", "docs/RAW_COLLECTION_GUIDE.md 逐字段解释单位、格式、必填条件、当前状态和导出要求。"),
        ("当前状态", "已有：历史活动 TCX／FIT、42 天／16 周训练序列；缺失：官方 GPX、结束后 30 分钟恢复 HR；其余多为部分覆盖。"),
    ]
    for index, (label, text) in enumerate(rows, 3):
        start[f"A{index}"] = label
        start[f"A{index}"].font = Font(bold=True, color=GREEN)
        start.merge_cells(start_row=index, start_column=2, end_row=index, end_column=8)
        start[f"B{index}"] = text
        start[f"B{index}"].alignment = Alignment(wrap_text=True, vertical="top")
        start.row_dimensions[index].height = 36
    start["A13"] = "工作表"
    start["B13"] = "当前状态"
    start["C13"] = "用途"
    for cell in (start["A13"], start["B13"], start["C13"]):
        cell.fill = PatternFill("solid", fgColor=GREEN)
        cell.font = Font(color="FFFFFF", bold=True)
    for row_index, (name, spec) in enumerate(SHEETS.items(), 14):
        start[f"A{row_index}"] = name
        start[f"B{row_index}"] = spec["status"]
        start[f"C{row_index}"] = spec["purpose"]
        start[f"C{row_index}"].alignment = Alignment(wrap_text=True, vertical="top")
        start.row_dimensions[row_index].height = 36
        start[f"A{row_index}"].hyperlink = f"#{name}!A1"
        start[f"A{row_index}"].style = "Hyperlink"
        if spec["status"].startswith("缺失"):
            start[f"B{row_index}"].fill = PatternFill("solid", fgColor=LIGHT_ORANGE)
        elif spec["status"].startswith("已有"):
            start[f"B{row_index}"].fill = PatternFill("solid", fgColor=PALE)
    start["A27"] = "field_dictionary"
    start["B27"] = "说明"
    start["C27"] = "与 RAW_COLLECTION_GUIDE.md 同步生成的字段字典。"
    start["A27"].hyperlink = "#field_dictionary!A1"
    start["A27"].style = "Hyperlink"
    start.column_dimensions["A"].width = 26
    start.column_dimensions["B"].width = 28
    start.column_dimensions["C"].width = 110
    for col in range(4, 9):
        start.column_dimensions[get_column_letter(col)].width = 12
    start.freeze_panes = "A13"

    for name, spec in SHEETS.items():
        add_data_sheet(wb, name, spec)

    dictionary = wb.create_sheet("field_dictionary")
    dictionary.append(["sheet", "field", "meaning", "unit_or_format", "required", "allowed_values", "description"])
    for sheet_name, spec in SHEETS.items():
        for field in spec["fields"]:
            allowed = enum_for(field)
            dictionary.append([sheet_name, field, META[field][0], META[field][1], "必填" if field in spec["required"] else "条件／可选", ", ".join(allowed) if allowed else "按格式填写", META[field][2]])
    dictionary.append(["all", "row_type", "行用途", "EXAMPLE|INPUT", "必填", "EXAMPLE, INPUT", META["row_type"][2]])
    for cell in dictionary[1]:
        cell.fill = PatternFill("solid", fgColor=GREEN)
        cell.font = Font(color="FFFFFF", bold=True)
    dictionary.freeze_panes = "A2"
    dictionary.auto_filter.ref = f"A1:G{dictionary.max_row}"
    for col, width in zip("ABCDEFG", [24, 30, 24, 32, 16, 46, 80]):
        dictionary.column_dimensions[col].width = width
    for row in dictionary.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    dictionary.sheet_view.showGridLines = False

    lists = wb.create_sheet("lists")
    for index, (name, values) in enumerate(ENUMS.items(), 1):
        lists.cell(1, index, name)
        for row, value in enumerate(values, 2):
            lists.cell(row, index, value)
    lists.sheet_state = "hidden"
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT)


def md_cell(value: str) -> str:
    return str(value).replace("|", "／")


def build_guide() -> None:
    lines = [
        "# Raw 数据收集与字段说明｜使用指南",
        "",
        "> 配套工作簿：[RAW_COLLECTION_FORM.xlsx](../templates/RAW_COLLECTION_FORM.xlsx)。本指南与该工作簿的 `field_dictionary` 工作表由同一份字段定义生成。",
        "",
        "## 1. 我们现在有，还是缺？",
        "",
        "不是从零开始。历史 TCX／FIT 和可派生的 42 天／16 周训练序列已经存在，**不用重复提供**。当前真正缺失的是官方 GPX／完整路线和结束后至少 30 分钟恢复心率；比赛分段、官方检查点／关门、实时持久化 GPS／HR、日级背景与独立验证仍为部分覆盖。",
        "",
        "- **已有**：393 个活动、15 场赛事，13／15 场有匹配 TCX；可由历史活动派生训练负荷。",
        "- **部分**：F01 可用的净成绩与部分官方记录、数值关门 11 场、CP 6 场、历史 TCX 与 APP 蓝牙心率、部分 RHR／睡眠背景。",
        "- **缺失**：官方 GPX／完整路线、可信恢复流与结束语义。",
        "",
        "工作簿用于**补缺口、新增活动和新增赛事**，已有历史数据无需重复收集。",
        "",
        "## 2. 使用方式",
        "",
        "1. 先填 `manifest`，确定 `subject_id／activity_id／race_id／session_id` 与原始文件的对应关系。",
        "2. 再按工作表补原始 TCX／FIT／GPX、证书、连续流、日级背景与授权。",
        "3. 每张表都保留一行 `EXAMPLE`，它只演示格式，**全部为虚构值**；正式导出前删除或过滤 `EXAMPLE`。",
        "4. `INPUT` 行为数据录入区。浅橙色为必填或条件必填，浅绿色为公式列，白色为可选或条件字段。",
        "5. 原始文件与表格一起提供，不要只给处理后的平均值或截图。",
        "",
        "## 3. 通用格式与底线",
        "",
        "- 日期时间：ISO 8601，保留原始时区，例如 `2026-12-06T08:00:00+08:00`。",
        "- 时长：秒；距离：按字段名使用米或公里；速度：米／秒；配速：秒／公里；心率：bpm；海拔／爬升：米。",
        "- 缺失：留空，不补零、不填“正常”、不伪造标签；异常保留质量标记。",
        "- `available_time <= prediction_time` 才能进入该次预测；不使用未来轨迹、未来心率或赛后汇总构造当时特征。",
        "- 官方净成绩、枪声成绩、设备用时和 Lap 累计用时分别保存，不互相覆盖。",
        "- 自设检查点的 `plan_buffer` 与官方关门的 `cutoff_buffer` 不混用。",
        "- 健康数据去标识，功能使用与模型训练授权分开，传输和存储走受控渠道。",
        "",
        "## 4. 与当前代码直接兼容的最小字段",
        "",
        "### `race_labels.csv`",
        "",
        "```text",
        "race_id,event_type,date,net_time_sec,distance_km",
        "```",
        "",
        "### `activity_laps.csv`",
        "",
        "```text",
        "activity_id,event_type,date,lap_index,lap_time_sec,lap_distance_km,avg_hr",
        "```",
        "",
        "工作簿在这两组最小字段之后增加研究字段。`lap_index` 必须从 1 连续递增；`date` 使用 ISO 8601；时长为秒、距离为公里、平均心率为 bpm。",
        "",
        "## 5. 工作表与逐字段字典",
        "",
        "“必填”是该表最小接入条件；“条件／可选”表示按功能或场景补充，缺失时请留空并说明原因。",
        "",
    ]
    for sheet_name, spec in SHEETS.items():
        lines.extend([
            f"### `{sheet_name}`｜{spec['status']}",
            "",
            spec["purpose"],
            "",
            "| 字段 | 含义 | 单位／格式 | 必填性 | 允许值／填写方式 | 说明 |",
            "|---|---|---|---|---|---|",
        ])
        for field in spec["fields"]:
            allowed = enum_for(field)
            lines.append(f"| `{field}` | {md_cell(META[field][0])} | {md_cell(META[field][1])} | {'必填' if field in spec['required'] else '条件／可选'} | {md_cell(', '.join(allowed) if allowed else '按格式填写')} | {md_cell(META[field][2])} |")
        lines.extend(["", "`row_type`：`EXAMPLE` 为虚构示例，`INPUT` 为数据录入行。", ""])
    lines.extend([
        "## 6. 推荐的返回包结构",
        "",
        "```text",
        "raw_inbox/",
        "├── manifest.csv",
        "├── activities/<activity_id>.tcx|fit",
        "├── races/<race_id>/certificate + labels.csv + activity.tcx",
        "├── courses/<race_id>/course.gpx + checkpoints.csv + rules.csv",
        "├── streams/<activity_id>.csv|json",
        "├── recovery/<activity_id>.csv",
        "├── context/daily.csv",
        "└── environment/<race_id>.csv",
        "```",
        "",
        "原始文件不覆盖；清洗或转换后生成新版本并保留 `file_sha256、data_version、available_time`。",
        "",
        "## 7. 验收清单",
        "",
        "- 关联键能连接活动、赛事、路线、目标和真实结果；",
        "- 原始序列存在，时间戳、单位、时区和设备信息完整；",
        "- 缺失为空，异常有质量说明，没有未来数据泄漏；",
        "- 功能使用与模型训练授权明确，来源与版本可追溯；",
        "- `race_labels` 和 `activity_laps` 的最小字段顺序未被改动；",
        "- 官方 GPX 未提供时不声称精确地形，恢复标签不足时不输出恢复天数或准备度。",
        "",
    ])
    GUIDE.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    build_workbook()
    build_guide()
    print(f"Saved: {OUTPUT}")
    print(f"Saved: {GUIDE}")
