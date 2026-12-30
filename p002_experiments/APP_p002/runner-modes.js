(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.RunnerModes = api;
})(typeof window !== "undefined" ? window : globalThis, function () {
  const MODES = [
    {
      id: "free_run",
      title: "自由跑",
      shortTitle: "自由",
      subtitle: "不设固定路线",
      description: "按今天的时间和感觉跑，保留实时心率、距离与历史参考。",
      preNote: "适合日常训练。F12 目标模型仍为 PLANNED，当前建议只按历史参考解释。",
      liveTitle: "自由跑 · 日常训练",
      evidenceLabel: "历史参考 · 模型未验证",
    },
    {
      id: "planned_route",
      title: "规划路线",
      shortTitle: "路线",
      subtitle: "按路线与检查点",
      description: "先定距离和参考时间，在训练中查看路线进度与检查点参考。",
      preNote: "使用本地演示路线。F03 仅作参考分配，F05 覆盖不代表预测精度。",
      liveTitle: "规划路线 · 参考导航",
      evidenceLabel: "参考导航 · 非验证 ETA",
    },
    {
      id: "race",
      title: "正式比赛",
      shortTitle: "比赛",
      subtitle: "按赛事与官方规则",
      description: "选择比赛项目，复用现有比赛通道与历史成绩参考。",
      preNote: "没有赛事 race_id、官方 GPX、检查点与关门规则时，不输出官方 ETA 或关门余量。",
      liveTitle: "正式比赛 · 证据门控",
      evidenceLabel: "F01 历史参考 · 官方功能按数据开放",
    },
  ];

  const EVIDENCE = {
    F01: "RESULT_LOCKED",
    F02: "PLANNED",
    F03: "REFERENCE_ONLY",
    F04: "PLANNED",
    F05: "COVERAGE_ONLY",
    F06: "PLANNED",
    F07: "PLANNED",
    F08: "PLANNED",
    F09: "BLOCKED",
    F10: "BLOCKED",
    F11: "PLANNED",
    F12: "PLANNED",
    F13: "PLANNED",
  };

  function getMode(id) {
    return MODES.find((mode) => mode.id === id) || MODES[0];
  }

  function createSessionPlan(modeId, overrides) {
    const overridesSafe = overrides || {};
    return {
      plan_version: overridesSafe.plan_version || 1,
      goal_type: modeId === "race" ? "race" : modeId === "planned_route" ? "route" : "daily",
      goal_mode: modeId === "planned_route" ? "distance" : "open",
      target_distance_m: modeId === "planned_route" ? Number(overridesSafe.target_distance_m) || 5000 : null,
      target_finish_elapsed_sec: modeId === "planned_route" ? Number(overridesSafe.target_finish_elapsed_sec) || 2100 : null,
      route_id: modeId === "planned_route" ? "local-demo-5k" : null,
      race_id: modeId === "race" ? overridesSafe.race_id || "unassigned-race" : null,
      checkpoints: [],
    };
  }

  function routeCheckpoints(targetDistanceM) {
    const target = Math.max(1000, Number(targetDistanceM) || 5000);
    return [
      { id: "start", label: "起点", distanceM: 0 },
      { id: "half", label: "中途检查点", distanceM: target / 2 },
      { id: "finish", label: "终点", distanceM: target },
    ];
  }

  function routeProgress(distanceM, targetDistanceM) {
    const target = Math.max(1000, Number(targetDistanceM) || 5000);
    const current = Math.max(0, Number(distanceM) || 0);
    const checkpoints = routeCheckpoints(target);
    const next = checkpoints.find((checkpoint) => checkpoint.distanceM > current) || checkpoints[checkpoints.length - 1];
    return {
      percent: Math.min(100, current / target * 100),
      remainingM: Math.max(0, target - current),
      next,
      checkpoints,
    };
  }

  function reachedCheckpoint(distanceM, targetDistanceM) {
    const current = Math.max(0, Number(distanceM) || 0);
    const checkpoints = routeCheckpoints(targetDistanceM);
    return checkpoints.filter((checkpoint) => checkpoint.distanceM <= current).at(-1) || checkpoints[0];
  }

  function predictionLog(functionId, modeId, plan, response) {
    return {
      request_id: response && response.request_id ? response.request_id : null,
      function_id: functionId,
      session_mode: modeId,
      plan_version: plan.plan_version,
      evidence_level: response && response.evidence_level ? response.evidence_level : "S0",
      registry_status: EVIDENCE[functionId] || "PLANNED",
      model_version: response && response.model_version ? response.model_version : null,
      feature_version: response && response.feature_version ? response.feature_version : null,
      fallback_used: Boolean(response && response.fallback_used),
      quality_flags: response && response.quality_flags ? response.quality_flags.slice() : ["MISSING_DATA"],
      reason_codes: response && response.reason_codes ? response.reason_codes.slice() : ["MISSING_DATA"],
    };
  }

  return { MODES, EVIDENCE, getMode, createSessionPlan, routeCheckpoints, routeProgress, reachedCheckpoint, predictionLog };
});
