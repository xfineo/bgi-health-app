(function attachI18n(root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) {
    root.AppI18n = api;
    if (root.document) api.mount();
  }
})(typeof window !== "undefined" ? window : null, function createI18n() {
  "use strict";

  const EXACT = {
    "运动主页": "Exercise",
    "刚加入": "Welcome",
    "先完成这份问卷": "Complete this questionnaire",
    "填完后，APP 会给各项运动一个初期心率参考区间。": "Afterwards, the app will estimate an initial heart-rate zone for each sport.",
    "上一步": "Back",
    "下一步": "Next",
    "生成初期区间": "Create initial zones",
    "完成问卷": "Finish",
    "欢迎": "Welcome",
    "准备进入主页": "Ready for your home page",
    "问卷已经完成。": "Your questionnaire is complete.",
    "进入主页": "Go to home",
    "首页": "Home",
    "运动": "Exercise",
    "饮食": "Diet",
    "我的": "Profile",
    "记录": "Log",
    "今日": "Today",
    "我的运动": "My exercise",
    "体重、饮食和运动记录。": "Weight, diet and exercise logs.",
    "选择不同的运动。": "Choose a sport.",
    "热量预算和营养比例。": "Calorie budget and macro ratios.",
    "先看训练前，再开始这一次。": "Review the pre-workout guidance before starting.",
    "训练与比赛": "Training & racing",
    "训练": "Training",
    "比赛": "Race",
    "跑步": "Run",
    "公路全马": "Marathon",
    "公路半马": "Half marathon",
    "越野跑": "Trail run",
    "骑行": "Ride",
    "游泳": "Swim",
    "登山": "Mountaineering",
    "徒步": "Hike",
    "户外探险": "Outdoor adventure",
    "椭圆机": "Elliptical",
    "划船机": "Rowing machine",
    "爬楼": "Stair climbing",
    "力量训练": "Strength training",
    "自由训练": "Free workout",
    "乒乓球": "Table tennis",
    "球类": "Ball sports",
    "自由潜水": "Freediving",
    "水肺潜水": "Scuba diving",
    "健走": "Walk",
    "跳绳": "Jump rope",
    "其他运动": "Other sports",
    "更多项目": "More sports",
    "力量、游泳、球类等，点进去选择": "Strength, swimming, ball sports and more",
    "连续活动": "Activity Day",
    "目标、委托与游戏化陪伴": "Goals, quests and playful coaching",
    "打开连续活动游戏页面": "Open Activity Day",
    "返回APP首页": "Back to app home",
    "返回": "Back",
    "返回主页": "Back to home",
    "返回运动": "Back to exercise",
    "返回训练前": "Back to pre-workout",
    "返回饮食": "Back to diet",
    "返回运动主页": "Back to exercise home",
    "关闭": "Close",
    "保存": "Save",
    "删除": "Delete",
    "编辑": "Edit",
    "取消": "Cancel",
    "确认": "Confirm",
    "添加": "Add",
    "重置": "Reset",
    "展开": "Expand",
    "收起": "Collapse",
    "开始": "Start",
    "结束": "End",
    "暂停": "Pause",
    "继续": "Resume",
    "完成": "Done",
    "设置": "Settings",
    "提醒设置": "Alert settings",
    "通知设置": "Notification settings",
    "账号设置": "Account settings",
    "是": "Yes",
    "否": "No",
    "不清楚": "Unknown",
    "不愿透露": "Prefer not to say",
    "不知道": "Don't know",
    "未填写": "Not provided",
    "未采集": "Not collected",
    "暂无数据": "No data",
    "尚未记录": "No logs yet",
    "先不发展": "Not in this version",
    "还没有记录": "No logs yet",
    "还没有完成的记录。": "No completed logs yet.",
    "男": "Male",
    "女": "Female",
    "性别": "Sex",
    "年龄": "Age",
    "出生日期": "Date of birth",
    "上下滚动选择年、月、日。后台按当天计算周岁。": "Scroll to select year, month and day. Age is calculated from today.",
    "请选择": "Select",
    "请滚动选择完整日期。未选择前，不会记成不知道。": "Scroll to select a complete date. It will not be marked as unknown until you choose that option.",
    "不知道出生日期": "I don't know my date of birth",
    "身高": "Height",
    "体重": "Weight",
    "目标体重": "Goal weight",
    "当前体重": "Current weight",
    "理想体重": "Ideal weight",
    "身体指标": "Body metrics",
    "个人资料": "Profile",
    "训练背景": "Training background",
    "每周训练": "Weekly training",
    "长期训练": "Long-term training",
    "规律训练": "Regular training",
    "新手": "Beginner",
    "安全筛查": "Safety screening",
    "已知心血管疾病": "Known cardiovascular disease",
    "是否服用影响心率的药物": "Do you take medication that affects heart rate?",
    "查看 P002 演示数据": "View P002 demo data",
    "请选择一项。不清楚或不愿透露需要你自己点。": "Select one. Choose Unknown or Prefer not to say explicitly if needed.",
    "可多选，也可以一项都不选。跑步含户外和室内，骑行含户外骑行和室内单车。": "Select any sports, or none. Running and cycling include outdoor and indoor options.",
    "只能从上一问已选项目里多选。跑步和骑行不再分户外、室内。": "Choose only from the sports selected above. Running and cycling are not split by location.",
    "还没有勾选会做的运动，所以主要运动保持为空。": "No sports selected, so primary sports remains empty.",
    "身高、体重": "Height & weight",
    "最好填写。不知道需要你自己点。": "Please provide these if you can. Select Unknown explicitly if needed.",
    "身高 cm": "Height (cm)",
    "不知道身高": "Height unknown",
    "改为填写身高": "Enter height",
    "体重 kg": "Weight (kg)",
    "不知道体重": "Weight unknown",
    "改为填写体重": "Enter weight",
    "身高或体重未知，无法按 BMI 建议。可以自己填写，或先不设目标。": "Height or weight is unknown, so no BMI-based suggestion is available. Enter a goal yourself or skip for now.",
    "理想体重 kg": "Goal weight (kg)",
    "先不设目标": "Skip goal for now",
    "改为填写理想体重": "Enter goal weight",
    "请选择训练经验。不知道需要你自己点。": "Select your training experience. Choose Unknown if needed.",
    "每周训练次数": "Weekly sessions",
    "不知道每周次数": "Unknown weekly sessions",
    "改为填写每周次数": "Enter weekly sessions",
    "每周训练小时": "Weekly training hours",
    "不知道每周时长": "Unknown weekly hours",
    "改为填写每周时长": "Enter weekly hours",
    "优先连接蓝牙手表，读到后直接写入。只有你选择自己填写时，才需要打字。": "Connect a Bluetooth watch to fill this automatically. Enter manually only if you prefer.",
    "连接手表读取": "Read from watch",
    "自己填写": "Enter manually",
    "之后再测": "Measure later",
    "请在安静环境坐下休息几分钟，再连接手表。": "Sit quietly for a few minutes before connecting your watch.",
    "尚未连接手表。": "Watch not connected.",
    "静息心率 bpm": "Resting HR (bpm)",
    "先按没有静息心率计算。之后测到再重算。": "Continue without resting HR for now. You can recalculate after measuring it.",
    "请在系统弹窗里选择手表或心率带。": "Select a watch or HR strap in the system dialog.",
    "没有读到手表数据。可以重试，或改成自己填写。": "No watch data received. Try again or enter it manually.",
    "已写入：": "Saved:",
    "安全项不是“否”。先咨询医生，暂不输出最佳心率区间。": "Your safety responses require caution. Consult a clinician before using a target HR zone.",
    "估计陆上最大心率": "Estimated max land HR",
    "年龄按平均估计。": "Age estimated from population average.",
    "年龄按平均估计。尚未测静息心率，先按最大心率百分比。训练背景按保守档。个体误差可能 ±10 bpm。": "Age estimated from population average. No resting HR yet; using % of max HR. Using a conservative training adjustment. Individual variation may be ±10 bpm.",
    "年龄按 average 估计. not yet 测静息 HR, 先按最大 HR 百分比. workout 背景按保守档. 个体误差可能 ±10 bpm.": "Age estimated from population average. No resting HR yet; using % of max HR. Using a conservative training adjustment. Individual variation may be ±10 bpm.",
    "年龄按平均估计。尚未测静息心率，先按最大心率百分比。训练背景按标准档。个体误差可能 ±10 bpm。": "Age estimated from population average. No resting HR yet; using % of max HR. Using a standard training adjustment. Individual variation may be ±10 bpm.",
    "尚未测静息心率，先按最大心率百分比。": "No resting HR yet; using % of max HR.",
    "训练背景按保守档。": "Using a conservative training adjustment.",
    "训练背景按标准档。": "Using a standard training adjustment.",
    "个体误差可能 ±10 bpm。": "Individual variation may be ±10 bpm.",
    "不出区间": "No zone provided",
    "先咨询医生": "Consult a clinician first",
    "只做安全监测": "Safety monitoring only",
    "游泳最大心率下移 10–15 bpm": "Swimming max HR adjusted down by 10–15 bpm",
    "辅助": "Secondary",
    "主建议看主观用力": "Use perceived exertion as the primary guide",
    "看平均强度": "Use average intensity",
    "主要": "Primary",
    "跑步含户外和室内，骑行含户外骑行和室内单车。风、坡度、气温和跑步机皮带改变的是这个心率下的配速。": "Running and cycling include outdoor and indoor options. Wind, hills, temperature, and treadmill belts affect pace at the same HR.",
    "静息心率": "Resting HR",
    "初期区间": "Initial zones",
    "初期参考": "Initial reference",
    "会做哪些运动": "Which sports do you do?",
    "主要运动": "Primary sports",
    "未选运动": "No sports selected",
    "未选主要运动": "No primary sports selected",
    "心率": "HR",
    "平均心率": "Average HR",
    "实时心率监测与预测": "Live heart-rate monitoring & forecast",
    "重新连接手表心率": "Reconnect watch HR",
    "手表": "Watch",
    "已连接": "Connected",
    "已接入": "Connected",
    "速度": "Speed",
    "时长": "Duration",
    "距离": "Distance",
    "配速": "Pace",
    "消耗": "Burn",
    "摄入": "Intake",
    "热量": "Calories",
    "卡路里": "Calories",
    "热量记录": "Calorie log",
    "热量预算": "Calorie budget",
    "预算未定": "No budget yet",
    "基础代谢": "Basal metabolism",
    "运动消耗": "Exercise burn",
    "总消耗": "Total burn",
    "已消耗": "Burned",
    "今日热量": "Today's calories",
    "保持一致": "Maintain",
    "热量缺口适度": "Moderate deficit",
    "缺口过大": "Deficit too large",
    "热量适量超标": "Slight surplus",
    "过度超标": "Excess too large",
    "卡路里分析": "Calorie analysis",
    "运动分析": "Exercise analysis",
    "运动时长": "Exercise duration",
    "运动距离": "Exercise distance",
    "热量消耗排名": "Calorie burn ranking",
    "运动时长排名": "Duration ranking",
    "运动距离排名": "Distance ranking",
    "运动报告": "Exercise report",
    "饮食报告": "Diet report",
    "记运动": "Log exercise",
    "记饮食": "Log food",
    "快记": "Quick log",
    "早餐": "Breakfast",
    "早加餐": "Morning snack",
    "午餐": "Lunch",
    "午加餐": "Afternoon snack",
    "晚餐": "Dinner",
    "晚加餐": "Evening snack",
    "一餐": "Meal",
    "常用": "Frequent",
    "收藏": "Saved",
    "套餐": "Combos",
    "蔬果": "Fruit & vegetables",
    "肉蛋奶": "Protein foods",
    "主食": "Staples",
    "米饭": "Rice",
    "馒头": "Steamed bun",
    "煮面条": "Boiled noodles",
    "豆浆": "Soy milk",
    "牛奶": "Milk",
    "鸡蛋": "Egg",
    "苹果": "Apple",
    "香蕉": "Banana",
    "黄瓜": "Cucumber",
    "小白菜": "Bok choy",
    "番茄炒蛋": "Tomato egg stir-fry",
    "红烧肉": "Braised pork",
    "鸡胸肉": "Chicken breast",
    "早餐组合": "Breakfast combo",
    "午餐组合": "Lunch combo",
    "晚餐组合": "Dinner combo",
    "中国食物成分表": "China Food Composition Tables",
    "菜品参考值，营养随调味变化": "Reference dish values; nutrition varies with seasoning",
    "加入套餐": "Add to combo",
    "热量和营养": "Calories & nutrition",
    "三大营养素比例": "Macro ratio",
    "碳水": "Carbs",
    "蛋白质": "Protein",
    "脂肪": "Fat",
    "脂肪重量": "Fat mass",
    "肌肉": "Muscle",
    "肌肉率": "Muscle rate",
    "肌肉重量": "Muscle mass",
    "骨骼肌率": "Skeletal muscle rate",
    "骨骼肌重量": "Skeletal muscle mass",
    "去脂体重": "Fat-free mass",
    "骨量": "Bone mass",
    "内脏脂肪": "Visceral fat",
    "水分率": "Body water rate",
    "水含量": "Body water",
    "身体年龄": "Body age",
    "实际年龄": "Actual age",
    "肥胖度": "Obesity degree",
    "体脂率": "Body fat",
    "腰围": "Waist",
    "上臂围": "Upper-arm circumference",
    "前臂围": "Forearm circumference",
    "掌围": "Hand circumference",
    "大腿围": "Thigh circumference",
    "小腿围": "Calf circumference",
    "足长": "Foot length",
    "喝水": "Water",
    "含水": "Water",
    "目标": "Goal",
    "历史记录": "History",
    "历史场次": "Past sessions",
    "平均表现成绩": "Average performance",
    "平均距离": "Average distance",
    "平均配速": "Average pace",
    "近况对照": "Recent comparison",
    "上上次": "Two sessions ago",
    "上一次": "Last session",
    "这次预期": "This estimate",
    "开跑建议": "Pre-run guidance",
    "建议配速": "Suggested pace",
    "建议距离": "Suggested distance",
    "建议时长": "Suggested duration",
    "建议心率": "Suggested HR",
    "建议心率区间": "Suggested HR zone",
    "默认中等有氧带": "Default moderate aerobic zone",
    "历史参考": "Historical reference",
    "历史参考 · 模型未验证": "Historical reference · Model not validated",
    "history reference · model unvalidated": "Historical reference · Model not validated",
    "模型未验证": "Model unvalidated",
    "训练前": "Pre-workout",
    "训练中": "During workout",
    "赛后": "Post-race",
    "赛前": "Pre-race",
    "结果详情": "Result details",
    "恭喜完成运动": "Workout complete",
    "恢复与建议": "Recovery & advice",
    "历史参数更新": "Updates to your baseline",
    "今天怎么跑": "How will you run today?",
    "先选择本次训练方式": "Choose this workout",
    "自由跑": "Free run",
    "规划路线": "Planned route",
    "正式比赛": "Official race",
    "不设固定路线": "No fixed route",
    "按路线与检查点": "Route & checkpoints",
    "按赛事与官方规则": "Event & official rules",
    "按今天的时间和感觉跑，保留实时心率、距离与历史参考。": "Run by time and feel, with live HR, distance and historical reference.",
    "先定距离和参考时间，在训练中查看路线进度与检查点参考。": "Set distance and reference time, then follow route progress and checkpoints.",
    "选择比赛项目，复用现有比赛通道与历史成绩参考。": "Choose an event and use the existing race flow and historical results.",
    "开始自由跑": "Start free run",
    "开始规划路线": "Start planned route",
    "开始正式比赛": "Start official race",
    "今日自由跑": "Today's free run",
    "路线进度": "Route progress",
    "展开路线进度": "Expand route progress",
    "收起路线进度": "Collapse route progress",
    "下一检查点：": "Next checkpoint:",
    "中途检查点": "Midpoint",
    "起点": "Start",
    "终点": "Finish",
    "剩余": "Remaining",
    "展开地图": "Expand map",
    "收起地图": "Collapse map",
    "临时检查点": "Temporary checkpoints",
    "添加检查点": "Add checkpoint",
    "全览": "Fit route",
    "图层": "Layers",
    "定位中": "Locating",
    "等待定位": "Waiting for GPS",
    "当前信号弱，位置刷新可能不及时": "Weak signal; location updates may be delayed",
    "正在获取位置": "Getting location",
    "比赛暂停": "Race paused",
    "跑步暂停": "Run paused",
    "页面内提醒始终保留": "In-page alerts are always kept",
    "语音提醒": "Voice alerts",
    "震动提醒": "Vibration alerts",
    "系统通知": "System notifications",
    "检查点提醒": "Checkpoint alerts",
    "提醒": "Alerts",
    "全屏": "Full screen",
    "心率区间": "HR zone",
    "实际运动记录": "Workout log",
    "实际记录": "Actual log",
    "还没有这一次的记录": "No log for this workout yet",
    "个人资料与设置": "Profile & settings",
    "我的日历": "My calendar",
    "虚拟形象": "Avatar",
    "小织": "Zhi",
    "今日状态": "Today's status",
    "报告解读": "Report interpretation",
    "健康评估": "Health assessment",
    "早上": "Morning",
    "中午": "Noon",
    "晚上": "Evening",
    "季度": "Quarter",
    "年": "Year",
    "月": "Month",
    "日": "Day",
    "总计": "Total",
    "平均": "Average",
    "当前": "Current",
    "约": "Approx.",
    "名称": "Name",
    "删除这条记录": "Delete this log",
    "还没有记录饮食": "No food logged yet",
    "还没有运动记录": "No exercise logged yet",
    "这一天还没有运动记录。": "No exercise logged on this day.",
    "没有这道食物。": "Food not found.",
    "演示假设": "Demo assumption",
    "偏瘦": "Underweight",
    "标准": "Normal",
    "偏高": "High",
    "偏低": "Low",
    "超重": "Overweight",
    "偏胖": "Overweight",
    "太胖": "Obese",
    "肥胖": "Obese",
    "左上臂": "Left upper arm",
    "左前臂": "Left forearm",
    "左手": "Left hand",
    "右上臂": "Right upper arm",
    "右前臂": "Right forearm",
    "右手": "Right hand",
    "左大腿": "Left thigh",
    "左小腿": "Left calf",
    "左脚": "Left foot",
    "右大腿": "Right thigh",
    "右小腿": "Right calf",
    "右脚": "Right foot",
    "左上肢": "Left upper limb",
    "右上肢": "Right upper limb",
    "躯干": "Trunk",
    "左下肢": "Left lower limb",
    "右下肢": "Right lower limb",
    "胸": "Chest",
    "膳食纤维": "Dietary fiber",
    "维生素A": "Vitamin A",
    "维生素C": "Vitamin C",
    "维生素E": "Vitamin E",
    "胡萝卜素": "Carotene",
    "烟酸": "Niacin",
    "碘": "Iodine",
    "钙": "Calcium",
    "镁": "Magnesium",
    "铁": "Iron",
    "锌": "Zinc",
    "铜": "Copper",
    "锰": "Manganese",
    "钾": "Potassium",
    "磷": "Phosphorus",
    "硒": "Selenium",
    "胆固醇": "Cholesterol",
    "这是 P002 演示档案。跑步和比赛成绩来自原始 TCX 与证书转录。性别按你的说明设为男，年龄按 35 岁，身高 173 cm。体重 65.2 kg 取自身高约 173 cm 的男性马拉松跑者样本均值（Tanda, 2008）。静息心率原始数据为空，未填写。安全筛查暂按否，便于查看心率区间。饮食和喝水没有原始记录。 饮食没有原始记录，演示里按日常三餐和加餐补了一套假设摄入，方便看热量图。没有原始记录的日子，演示里按规律训练补了假设跑步，赛前会加长。喝水仍保持空白。": "This is the P002 demo profile. Run and race results come from original TCX files and certificate transcription. Sex is set to male as requested, age 35, height 173 cm. Weight is 65.2 kg, based on the mean for male marathon runners around 173 cm (Tanda, 2008). Resting HR is unavailable. Safety screening is set to No for zone preview. Diet and water have no original records. Demo meals are assumed to illustrate calorie charts; demo runs follow a regular plan with longer pre-race sessions. Water remains blank.",
    "我的档案": "My profile",
    "体重变化 --": "Weight change --",
    "保持一致。今日摄入和预算接近，体重和训练状态比较容易保持稳定。": "Maintain. Intake is close to budget, helping weight and training status stay stable.",
    "目标 65.2 公斤 · 还差 已达到": "Goal 65.2 kg · Achieved",
    "体重趋势": "Weight trend",
    "1 次记录": "1 log",
    "1 次 · 公里": "1 session · km",
    "0 次 · 公里": "0 sessions · km",
    "围度未采集": "Circumference not collected",
    "习惯": "Habits",
    "轻断食": "Intermittent fasting",
    "生理期": "Menstrual cycle",
    "健康测评": "Health assessment",
    "尚未开启": "Not enabled",
    "尚未测评": "Not assessed",
    "未开启": "Not enabled",
    "早": "B",
    "午": "L",
    "晚": "D",
    "动": "Ex",
    "食": "Food",
    "跑": "Run",
    "水": "Water",
    "去喝水": "Log water",
    "定位到当前位置": "Center on current location",
    "定位": "Center",
    "放大": "Zoom in",
    "缩小": "Zoom out",
    "查看完整路线": "View full route",
    "切换地图图层": "Toggle map layers",
    "实时运动胶囊": "Live workout capsule",
    "历史": "History",
    "返回 APP 首页": "Back to app home",
    "连续活动日虚拟场景": "Activity Day virtual scene",
    "连续活动虚拟场景": "Activity Day virtual scene",
    "切换小织教练": "Talk to Zhi coach",
    "户外山径": "Outdoor trail",
    "当前任务摘要": "Current quest summary",
    "耳机与音乐歌单设置": "Headphones & music settings",
    "连接蓝牙手表与 GPS": "Connect Bluetooth watch & GPS",
    "展开活动控制": "Expand activity controls",
    "编辑物品与负重，共 5 种物品": "Edit gear & weight, 5 item types",
    "小织教练": "Zhi coach",
    "收起教练": "Collapse coach",
    "给教练发送指令": "Send a command to coach",
    "发送": "Send",
    "移动导航": "Mobile navigation",
    "只有经过回顾确认的记录才会出现在这里。": "Only confirmed reviews appear here.",
    "徒步、骑行、跑步、步行、爬楼梯、力量训练、游泳、划船机、球类、休息、乘车、未分类": "Hike, Ride, Run, Walk, Stairs, Strength, Swim, Rowing, Ball sports, Rest, Transit, Unclassified",
    "已确认": "Confirmed",
    "活动消耗": "Activity burn",
    "跑步、爬楼梯、步行": "Run, Stairs, Walk",
    "我的主线目标": "My main goal",
    "问卷建立的主线会固定显示在旅途左上角，只有在这里保存后才会改写。": "Your questionnaire goal stays at the top-left of Journey and changes only when saved here.",
    "主线方向": "Goal direction",
    "轻盈减脂": "Light fat loss",
    "增肌与力量": "Muscle & strength",
    "建立习惯": "Build habits",
    "自由探索": "Free exploration",
    "每日活动目标（分钟）": "Daily activity goal (min)",
    "逐步积累有效活动时长": "Gradually accumulate active minutes. ",
    "今天完成 45 分钟活动": "Complete 45 min of activity today",
    "保存主线目标": "Save main goal",
    "成就勋章墙": "Achievement badges",
    "恢复、真实记录和安全选择同样值得被看见。": "Recovery, honest logs and safe choices deserve recognition.",
    "代币": "Tokens",
    "初次启程": "First journey",
    "确认第一份连续活动日报告": "Confirm your first Activity Day report",
    "2026/12/29 解锁": "Unlocked 2026/12/29",
    "真实记录者": "Honest logger",
    "在一天内记录两类不同事件": "Log two event types in one day",
    "恢复也是任务": "Recovery is a quest too",
    "接受一次恢复改派并完成状态复查": "Accept a recovery reassignment and complete a status check-in",
    "尚未解锁": "Locked",
    "懂得撤离": "Know when to stop",
    "在高负荷时选择暂停或结束活动": "Pause or stop when load is high",
    "一举多得": "Double progress",
    "一次活动同时推进两条任务链": "Progress two quest chains in one activity",
    "时间线编辑": "Timeline editor",
    "在回顾页修正一项活动分类": "Correct an activity category in Review",
    "数据与主体桥接": "App data bridge",
    "原型暂不修改主体 APP，通过版本化 JSON 快照预留后续连接。": "This prototype does not modify the main app. Versioned JSON snapshots prepare future integration.",
    "当前契约：activity-day-v1": "Current schema: activity-day-v1",
    "包含目标、活动段、生活事件、任务、恢复、代币、勋章与历史。浏览器内使用 IndexedDB 持久化。": "Includes goals, segments, life events, quests, recovery, tokens, badges and history. Persisted in IndexedDB.",
    "活动段": "Segments",
    "生活事件": "Life events",
    "主体连接": "Main app connection",
    "导出 JSON 快照": "Export JSON snapshot",
    "供后续主体 APP 读取同一数据契约": "For the main app to read the same schema later",
    "原型数据管理": "Prototype data management",
    "重置会清除此浏览器中的问卷、活动和历史，不影响其他 APP。": "Reset clears questionnaire, activities and history in this browser only. Other apps are unaffected.",
    "重置独立原型": "Reset standalone prototype",
    "今日委托": "Today's quests",
    "恢复优先": "Recovery first",
    "条任务": "quests",
    "1 quests": "1 quest",
    "规则支线 · 恢复置顶": "Rule-based quest · Recovery pinned",
    "状态复查": "Status check-in",
    "完成一次恢复相关记录或休息段": "Log one recovery event or rest segment",
    "主线": "Main quest",
    "主线每日步骤": "Daily steps for main quest",
    "今日有效活动": "Active time today",
    "任意已确认运动段累计计入": "All confirmed exercise segments count",
    "先活动 10 分钟": "Start with 10 min",
    "从能完成的低门槛活动开始": "Start with an easy activity",
    "记录一次今日状态": "Log today's status once",
    "补给、喝水或主观感受均可": "Food, water, or perceived exertion",
    "补给, water 或主观感受均可": "Food, water, or perceived exertion",
    "diet, water 或主观感受均可": "Food, water, or perceived exertion",
    "日常习惯": "Daily habits",
    "规则支线 · 选做": "Rule-based quest · Optional",
    "如实记录补给": "Log food and drink honestly",
    "饮食、喝水或主观感受均可": "Food, water, or perceived exertion",
    "补水两次": "Drink water twice",
    "每次喝水后记录，选做": "Log each drink; optional",
    "探索线": "Exploration",
    "探索新路线": "Explore a new route",
    "户外活动累计 30 分钟": "30 min of outdoor activity",
    "连续活动日": "Activity Day",
    "待命": "Standby",
    "活动": "Activities",
    "委托": "Quests",
    "旅途": "Journey",
    "主线进度": "Main goal progress",
    "提升耐力": "Build endurance",
    "详细": "Details",
    "平面": "2D",
    "音乐": "Music",
    "等待启程": "Ready to start",
    "尚未选择活动": "No activity selected",
    "体力": "Stamina",
    "你的随身教练": "Your personal coach",
    "先建立目标，我会把大目标拆成今天能完成的小委托。": "Set your goal first, and I'll break it down into small quests you can complete today.",
    "目标已建立。我会根据每次活动和恢复状态，重新安排接下来的委托。": "Goal saved. I'll adjust upcoming quests based on your activities and recovery.",
    "主目标": "Main goal",
    "已记录疲劳感，恢复任务会参考这条信息。": "Fatigue logged. Recovery quests will use this information.",
    "已切换为徒步，连续日活不中断。": "Switched to hiking. Activity Day continues.",
    "已切换为 hike, 连续日活 no 中断.": "Switched to hiking. Activity Day continues.",
    "switched to hike, Activity Day no 中断.": "Switched to hiking. Activity Day continues.",
    "采集已结束。先检查和编辑，再确认加入历史。": "Capture ended. Review and edit before confirming to history.",
    "回顾已确认并加入历史，代币与勋章也已结算。": "Review confirmed and saved to history. Tokens and badges settled.",
    "report 已 confirm 并加入 history, 代币与勋章也已结算.": "Review confirmed and saved to history. Tokens and badges settled.",
    "report 已 confirm 并加入 history, tokens and badges settled.": "Review confirmed and saved to history. Tokens and badges settled.",
    "我喝了一支葡萄糖": "I had a glucose drink",
    "现在开始爬楼梯": "Start stair climbing now",
    "我觉得有点累": "I feel a bit tired",
    "原型使用文字解析指令，尚未接入真实语音识别。": "This prototype interprets text commands; speech recognition is not available yet.",
    "自由跑 · 日常训练": "Free run · Daily workout",
    "没有固定路线时，不生成检查点 ETA。当前只展示实际距离、时间与心率，历史建议不等于个人预测模型。": "No fixed route: checkpoint ETA is not generated. Only actual distance, time and HR are shown. Historical suggestions are not a personal prediction model.",
    "＋ 临时检查点": "+ Temporary checkpoint",
    "速度 km/h": "Speed km/h",
    "已用时": "Elapsed",
    "没有读到手表心率。可以重试连接。": "No watch HR data. Try reconnecting.",
    "等待心率数据": "Waiting for HR data",
    "红线是实际心率。虚线是历史平均心率 138 bpm，作为这次的预测参考。个人预测模型还没接入。": "Red line: actual HR. Dashed line: historical average HR 138 bpm, used only as reference. Personal prediction model is not connected.",
    "个人主页": "Profile home",
    "身体状态": "Body status",
    "目标管理": "Goal management",
    "我的画像": "My health profile",
    "超过了 -- 的同龄人": "Above --% of peers",
    "综合得分需要体脂等体测数据。身高、体重和 BMI 可以先看，其余指标未采集时保持空白。": "Overall scoring requires body-fat and other measurements. Height, weight and BMI are available; unmeasured metrics remain blank.",
    "综合得分": "Overall score",
    "报告分析": "Report analysis",
    "比上次 --": "vs last --",
    "比去年 --": "vs last year --",
    "当前 BMI 21.8，属于标准。体脂未采集，体型判断先空着。建议保持已有运动记录，并在方便时补测体脂和静息心率。": "Current BMI is 21.8, within the normal range. Body fat was not collected, so body-type assessment remains blank. Keep logging exercise and measure body fat and resting HR when convenient.",
    "点击可添加状态": "Tap to add status",
    "岁": "years",
    "当日运动": "Today's exercise",
    "建议预算 · 含运动": "Suggested budget · incl. exercise",
    "多吃了": "Over by",
    "1 条": "1 entry",
    "一": "Mon",
    "二": "Tue",
    "三": "Wed",
    "四": "Thu",
    "五": "Fri",
    "六": "Sat",
    "先看近况和这次建议，再开始。": "Review recent performance and this suggestion before starting.",
    "适合日常训练。F12 目标模型仍为 PLANNED，当前建议只按历史参考解释。": "For daily training. F12 remains PLANNED; current suggestions are historical references only.",
    "最近一场": "Latest session",
    "上次、上上次，以及这次预期": "Last, previous, and this estimate",
    "早上好": "Good morning",
    "下午好": "Good afternoon",
    "晚上好": "Good evening",
  };

  const PHRASES = {
    "公里": "km", "千卡": "kcal", "公斤": "kg", "分钟": "min", "小时": "h", "毫升": "mL",
    "大卡": "kcal", "千焦": "kJ", "厘米": "cm", "心率": "HR", "配速": "pace", "距离": "distance",
    "时长": "duration", "消耗": "burn", "摄入": "intake", "运动": "exercise", "饮食": "diet",
    "记录": "log", "今日": "today", "返回": "back", "保存": "save", "删除": "delete", "编辑": "edit",
    "关闭": "close", "展开": "expand", "收起": "collapse", "开始": "start", "结束": "end",
    "暂停": "pause", "继续": "resume", "目标": "goal", "历史": "history", "平均": "average",
    "当前": "current", "建议": "suggested", "参考": "reference", "比赛": "race", "跑步": "run",
    "骑行": "ride", "健走": "walk", "徒步": "hike", "登山": "mountaineering", "游泳": "swim",
    "早餐": "breakfast", "午餐": "lunch", "晚餐": "dinner", "早加餐": "morning snack",
    "午加餐": "afternoon snack", "晚加餐": "evening snack", "体重": "weight", "身高": "height",
    "血压": "blood pressure", "血糖": "blood glucose", "饮水": "water", "喝水": "water",
    "体脂率": "body fat", "肌肉": "muscle", "脂肪": "fat", "蛋白质": "protein", "碳水": "carbs",
    "水分": "water", "热量": "calories", "基础代谢": "BMR", "运动报告": "exercise report",
    "饮食报告": "diet report", "提醒": "alert", "检查点": "checkpoint", "路线": "route",
    "地图": "map", "全览": "fit route", "图层": "layers", "起点": "start", "终点": "finish",
    "剩余": "remaining", "预计": "estimated", "实际": "actual", "官方": "official", "成绩": "result",
    "表现": "performance", "训练": "workout", "恢复": "recovery", "安全": "safety", "手表": "watch",
    "语音": "voice", "震动": "vibration", "系统通知": "system notification", "权限": "permission",
    "位置": "location", "信号": "signal", "连接": "connect", "数据": "data", "模型": "model",
    "预测": "forecast", "验证": "validated", "报告": "report", "主页": "home", "我的": "me",
    "账号": "account", "个人资料": "profile", "设置": "settings", "虚拟形象": "avatar",
    "食物": "food", "营养": "nutrition", "套餐": "combo", "收藏": "saved", "常用": "frequent",
    "主食": "staple", "蔬果": "fruit & vegetables", "肉蛋奶": "protein foods", "早餐组合": "breakfast combo",
    "午餐组合": "lunch combo", "晚餐组合": "dinner combo", "已消耗": "burned", "已完成": "completed",
    "已连接": "connected", "未连接": "not connected", "未完成": "not completed", "未验证": "unvalidated",
    "无数据": "no data", "暂无": "no", "没有": "no", "还没有": "no", "尚未": "not yet",
    "新增": "add", "添加": "add", "修改": "edit", "选择": "select", "查看": "view", "打开": "open",
    "下载": "download", "上传": "upload", "分享": "share", "搜索": "search", "输入": "enter",
    "填写": "enter", "提交": "submit", "确认": "confirm", "取消": "cancel", "完成": "done",
    "自由跑": "free run", "规划路线": "planned route", "正式比赛": "official race",
    "连续活动": "Activity Day", "今日状态": "today's status", "历史记录": "history",
    "当日": "today", "演示假设": "demo assumption", "标准": "normal",
    "已切换为": "switched to", "连续日活": "Activity Day", "代币与勋章也已结算": "tokens and badges settled",
    "回顾已确认并加入历史": "review confirmed and saved to history",
    "开跑建议": "start suggestion", "表现成绩": "performance", "平均表现成绩": "average performance",
    "实时心率监测与预测": "live HR monitoring & forecast", "中国食物成分表": "China Food Composition Tables",
  };

  const escapeRegExp = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const phrasePattern = new RegExp(Object.keys(PHRASES).sort((a, b) => b.length - a.length).map(escapeRegExp).join("|"), "g");
  const textRecords = new WeakMap();
  const attributeRecords = new WeakMap();
  let currentLanguage = "zh";
  let observer = null;
  let toggleButton = null;

  function translate(value) {
    if (typeof value !== "string" || !value.trim()) return value;
    const leading = value.match(/^\s*/)[0];
    const trailing = value.match(/\s*$/)[0];
    const core = value.trim().replace(/\s+/g, " ");
    if (currentLanguage !== "en") return value;
    if (EXACT[core]) return leading + EXACT[core] + trailing;
    const dynamicRules = [
      [/^1 quests$/, "1 quest"],
      [/^1 条任务$/, "1 quest"],
      [/^(\d+) 条任务$/, "$1 quests"],
      [/^今日热量 多了 ([\d.]+)$/, "Today: +$1 kcal"],
      [/^目标 ([\d.]+) 公斤 · 还差 已达到$/, "Goal $1 kg · Achieved"],
      [/^目标 ([\d.]+) 公斤 · 还差 ([\d.]+) 公斤$/, "Goal $1 kg · $2 kg to go"],
      [/^(\d+) 次记录$/, "$1 logs"],
      [/^(\d+) 次 · 公里$/, "$1 sessions · km"],
      [/^(\d+) 场，点开看每次成绩$/, "$1 sessions · tap for results"],
      [/^近 (\d+) 场$/, "Last $1"],
      [/^(\d{4})年(\d{1,2})月(\d{1,2})日$/, "$1-$2-$3"],
      [/^按近 (\d+) 场平均表现估算，感觉吃力就放慢。$/, "Estimated from the last $1 sessions. Slow down if it feels hard."],
      [/^多吃了([\d.]+) 千卡$/, "Over by $1 kcal"],
      [/^(\d+(?:\.\d+)?) 克$/, "$1 g"],
      [/^(\d+(?:\.\d+)?) 个$/, "$1 units"],
      [/^(\d+(?:\.\d+)?) 份$/, "$1 serving"],
      [/^按你的 BMI 建议 ([\d.]+) 公斤，可以改。$/, "BMI-based suggestion: $1 kg. You can edit it."],
      [/^周岁 (\d+)。$/, "Age $1."],
      [/^已连接 (.+)，正在读取心率。$/, "Connected to $1. Reading heart rate…"],
      [/^手表已写入静息心率 (\d+) bpm。$/, "Resting HR saved from watch: $1 bpm."],
      [/^正在读取手表心率 (\d+) bpm，请保持安静。$/, "Reading watch HR: $1 bpm. Please stay still."],
      [/^估计陆上最大心率 (\d+) bpm$/, "Estimated max land HR: $1 bpm"],
      [/^辅助 ([\d–-]+) bpm$/, "Secondary: $1 bpm"],
      [/^平均 ([\d–-]+) bpm$/, "Average: $1 bpm"],
    ];
    for (const [pattern, replacement] of dynamicRules) {
      if (pattern.test(core)) return leading + core.replace(pattern, replacement) + trailing;
    }
    const weekday = core.match(/^(\d{1,2})月(\d{1,2})日 周([一二三四五六日])$/);
    if (weekday) {
      const names = { 一: "Mon", 二: "Tue", 三: "Wed", 四: "Thu", 五: "Fri", 六: "Sat", 日: "Sun" };
      return `${leading}${weekday[1]}/${weekday[2]} ${names[weekday[3]]}${trailing}`;
    }
    let translated = core.replace(phrasePattern, (match) => ` ${PHRASES[match]} `);
    translated = translated
      .replace(/，/g, ", ").replace(/。/g, ". ").replace(/：/g, ": ")
      .replace(/；/g, "; ").replace(/（/g, " (").replace(/）/g, ") ")
      .replace(/、/g, ", ").replace(/？/g, "?").replace(/！/g, "!")
      .replace(/[ \t]+/g, " ").replace(/ +\./g, ".").replace(/ +,/g, ",");
    return leading + translated.trim() + trailing;
  }

  function translateTextNode(node, language, force = false) {
    const value = node.nodeValue;
    if (!value || !value.trim()) return;
    const parent = node.parentElement;
    if (!parent || parent.closest("script,style,.language-switch")) return;
    let record = textRecords.get(node);
    if (!record) {
      record = { original: value, output: null };
      textRecords.set(node, record);
    } else if (record.output === value) {
      if (language === "en" && !force) return;
      if (language === "zh") {
        if (record.original !== value) node.nodeValue = record.original;
        record.output = null;
        return;
      }
    } else if (record.original !== value) {
      record.original = value;
      record.output = null;
    }
    if (language === "en") {
      currentLanguage = "en";
      const output = translate(record.original);
      if (output !== record.original) {
        node.nodeValue = output;
        record.output = output;
      }
    } else if (record.original !== value) {
      node.nodeValue = record.original;
      record.output = null;
    }
  }

  function translateAttribute(element, name, language, force = false) {
    if (!(element instanceof Element) || element.closest(".language-switch")) return;
    const value = element.getAttribute(name);
    if (!value || !value.trim()) return;
    let byName = attributeRecords.get(element);
    if (!byName) {
      byName = {};
      attributeRecords.set(element, byName);
    }
    let record = byName[name];
    if (!record) {
      record = byName[name] = { original: value, output: null };
    } else if (record.output === value) {
      if (language === "en" && !force) return;
      if (language === "zh") {
        if (record.original !== value) element.setAttribute(name, record.original);
        record.output = null;
        return;
      }
    } else if (record.original !== value) {
      record.original = value;
      record.output = null;
    }
    if (language === "en") {
      currentLanguage = "en";
      const output = translate(record.original);
      if (output !== record.original) {
        element.setAttribute(name, output);
        record.output = output;
      }
    } else if (record.original !== value) {
      element.setAttribute(name, record.original);
      record.output = null;
    }
  }

  function walk(node, language, force = false) {
    if (!node) return;
    if (node.nodeType === Node.TEXT_NODE) {
      translateTextNode(node, language, force);
      return;
    }
    if (!(node instanceof Element)) return;
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
    let current = walker.currentNode;
    while (current) {
      translateTextNode(current, language, force);
      current = walker.nextNode();
    }
    ["placeholder", "aria-label", "title"].forEach((name) => {
      if (node.hasAttribute(name)) translateAttribute(node, name, language, force);
      node.querySelectorAll(`[${name}]`).forEach((element) => translateAttribute(element, name, language, force));
    });
  }

  function refreshTranslatedText() {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node = walker.nextNode();
    while (node) {
      const parent = node.parentElement;
      const value = node.nodeValue;
      if (parent && !parent.closest("script,style,.language-switch") && value && value.trim()) {
        currentLanguage = "en";
        const output = translate(value);
        if (output !== value) {
          const previous = textRecords.get(node);
          const original = previous && /[\u4e00-\u9fff]/.test(previous.original) ? previous.original : value;
          textRecords.set(node, { original, output });
          node.nodeValue = output;
        }
      }
      node = walker.nextNode();
    }
    document.querySelectorAll("span,button,p,strong,h1,h2,h3,h4,label,a,td,th").forEach((element) => {
      if (element.children.length > 0 || element.closest(".language-switch")) return;
      const value = element.textContent;
      if (!value || !value.trim()) return;
      currentLanguage = "en";
      const output = translate(value);
      if (output !== value) element.textContent = output;
    });
  }

  function updateToggle() {
    if (!toggleButton) return;
    const isZh = currentLanguage === "zh";
    toggleButton.innerHTML = `<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M3 12h18M12 3c3 3.4 3 14.6 0 18M12 3c-3 3.4-3 14.6 0 18" fill="none" stroke="currentColor" stroke-width="1.5"/></svg><span>${isZh ? "EN" : "中"}</span>`;
    const label = isZh ? "Switch to English" : "切换为中文";
    toggleButton.setAttribute("aria-label", label);
    toggleButton.setAttribute("title", label);
    toggleButton.setAttribute("data-language", currentLanguage);
  }

  function setLanguage(language) {
    currentLanguage = language === "en" ? "en" : "zh";
    try { localStorage.setItem("bgi-language", currentLanguage); } catch (_) { /* private mode */ }
    document.documentElement.lang = currentLanguage === "en" ? "en" : "zh-CN";
    document.title = currentLanguage === "en" ? "Exercise" : "运动主页";
    walk(document.body, currentLanguage, true);
    if (currentLanguage === "en") refreshTranslatedText();
    updateToggle();
  }

  function mount() {
    if (!document.body || toggleButton) return;
    try {
      const saved = localStorage.getItem("bgi-language");
      if (saved === "en" || saved === "zh") currentLanguage = saved;
    } catch (_) { /* private mode */ }
    toggleButton = document.createElement("button");
    toggleButton.type = "button";
    toggleButton.id = "languageSwitch";
    toggleButton.className = "language-switch";
    toggleButton.addEventListener("click", () => setLanguage(currentLanguage === "zh" ? "en" : "zh"));
    const phone = document.querySelector(".phone") || document.body;
    phone.appendChild(toggleButton);
    setLanguage(currentLanguage);
    observer = new MutationObserver((records) => {
      records.forEach((record) => {
        if (record.type === "characterData") {
          translateTextNode(record.target, currentLanguage);
          return;
        }
        if (record.type === "attributes") {
          translateAttribute(record.target, record.attributeName, currentLanguage);
          return;
        }
        record.addedNodes.forEach((node) => walk(node, currentLanguage));
      });
      if (currentLanguage === "en" && records.some((record) => record.type === "childList")) refreshTranslatedText();
    });
    observer.observe(document.body, {
      childList: true,
      subtree: true,
      characterData: true,
      attributes: true,
      attributeFilter: ["placeholder", "aria-label", "title"],
    });
  }

  return {
    mount,
    setLanguage,
    translate: (value, language = currentLanguage) => {
      const previous = currentLanguage;
      currentLanguage = language;
      const output = translate(value);
      currentLanguage = previous;
      return output;
    },
    getLanguage: () => currentLanguage,
    stop: () => { if (observer) observer.disconnect(); },
  };
});
