// Feedback: Alert, Toast, ProgressBar, Spinner, Skeleton, EmptyState
// @export Alert, Toast, ProgressBar, Spinner, Skeleton, EmptyState

var TONE_ICON = { info: "info", success: "circle-check", warning: "triangle-alert", danger: "circle-alert", neutral: "info" };

function Alert(props) {
  var tone = props.tone || "info";
  return h("div", { role: props.urgent ? "alert" : "status", className: cx("fw-alert", "fw-alert--" + tone, props.className) },
    h(Icon, { name: props.icon || TONE_ICON[tone], size: 20, className: "fw-alert__icon" }),
    h("div", { className: "fw-alert__body" },
      props.title ? h("p", { className: "fw-alert__title" }, props.title) : null,
      props.children ? h("div", { className: "fw-alert__text" }, props.children) : null,
      props.action ? h("div", { className: "fw-alert__action" }, props.action) : null),
    props.onDismiss ? h(NS.IconButton, { icon: "x", size: "sm", label: props.dismissLabel || "Dismiss", tooltip: false, onClick: props.onDismiss, className: "fw-alert__close" }) : null);
}

function Toast(props) {
  var tone = props.tone || "neutral";
  var paused = React.useRef(false);
  React.useEffect(function () {
    if (props.action || !props.duration || !props.onClose) return;
    var left = props.duration, t0 = Date.now(), timer;
    function tick() { timer = setTimeout(function () { if (paused.current) { t0 = Date.now(); tick(); } else props.onClose(); }, left); }
    tick();
    return function () { clearTimeout(timer); };
  }, [props.duration, !!props.action]);
  return h("div", { role: "status", "aria-live": "polite", className: cx("fw-toast", "fw-toast--" + tone, props.className),
    onMouseEnter: function () { paused.current = true; }, onMouseLeave: function () { paused.current = false; },
    onFocus: function () { paused.current = true; }, onBlur: function () { paused.current = false; } },
    tone !== "neutral" ? h(Icon, { name: TONE_ICON[tone], size: 20, className: "fw-toast__icon" }) : null,
    h("span", { className: "fw-toast__message" }, props.children),
    props.action ? h("button", { type: "button", className: "fw-toast__action", onClick: props.onAction }, props.action) : null,
    props.onClose ? h("button", { type: "button", className: "fw-toast__close", "aria-label": "Dismiss", onClick: props.onClose }, h(Icon, { name: "x", size: 16 })) : null);
}

function ProgressBar(props) {
  var max = props.max || 100, value = props.value;
  var indeterminate = value == null;
  var pct = indeterminate ? 0 : Math.max(0, Math.min(100, (value / max) * 100));
  return h("div", { className: cx("fw-progress", props.size === "sm" && "fw-progress--sm", props.tone && "fw-progress--" + props.tone, props.className) },
    props.hideLabel ? null : h("div", { className: "fw-progress__head" },
      h("span", { className: "fw-progress__label" }, props.label),
      !indeterminate && props.showValue !== false ? h("span", { className: "fw-progress__value" }, props.valueText || Math.round(pct) + "%") : null),
    h("div", { role: "progressbar", "aria-label": props.label, "aria-valuemin": indeterminate ? undefined : 0, "aria-valuemax": indeterminate ? undefined : max,
      "aria-valuenow": indeterminate ? undefined : value, "aria-valuetext": props.valueText, className: cx("fw-progress__track", indeterminate && "is-indeterminate") },
      h("span", { className: "fw-progress__fill", style: indeterminate ? null : { width: pct + "%" } })));
}

function Spinner(props) {
  var size = { sm: 16, md: 24, lg: 32 }[props.size || "md"];
  var svg = h("svg", { className: "fw-spinner__svg", width: size, height: size, viewBox: "0 0 24 24", "aria-hidden": true, focusable: "false" },
    h("circle", { cx: 12, cy: 12, r: 9.5, fill: "none", strokeWidth: 3, className: "fw-spinner__track" }),
    h("path", { d: "M12 2.5a9.5 9.5 0 0 1 9.5 9.5", fill: "none", strokeWidth: 3, strokeLinecap: "round", className: "fw-spinner__arc" }));
  if (props.decorative) return h("span", { className: cx("fw-spinner", props.className) }, svg);
  return h("span", { role: "status", className: cx("fw-spinner", props.className) }, svg, h("span", { className: "fw-sr-only" }, props.label || "Loading"));
}

function Skeleton(props) {
  var variant = props.variant || "text";
  if (variant === "text") {
    var lines = props.lines || 3, out = [];
    for (var i = 0; i < lines; i++) out.push(h("span", { key: i, className: "fw-skeleton fw-skeleton--text", style: { width: i === lines - 1 && lines > 1 ? "60%" : props.width || "100%" } }));
    return h("span", { className: "fw-skeleton__stack", "aria-hidden": true }, out);
  }
  return h("span", { "aria-hidden": true, className: cx("fw-skeleton", "fw-skeleton--" + variant, props.className), style: { width: props.width, height: props.height } });
}

function EmptyState(props) {
  return h("div", { className: cx("fw-empty", props.className) },
    props.icon ? h("span", { className: "fw-empty__icon" }, h(Icon, { name: props.icon, size: 24 })) : null,
    h("h3", { className: "fw-empty__title" }, props.title),
    props.children ? h("p", { className: "fw-empty__text" }, props.children) : null,
    props.action ? h("div", { className: "fw-empty__action" }, props.action) : null);
}

NS.Alert = Alert; NS.Toast = Toast; NS.ProgressBar = ProgressBar; NS.Spinner = Spinner; NS.Skeleton = Skeleton; NS.EmptyState = EmptyState;
