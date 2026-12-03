// Forms: TextField, TextArea, Select, Combobox, Checkbox, RadioGroup, Radio, Switch, Slider, DatePicker, FileUpload
// @export TextField, TextArea, Select, Combobox, Checkbox, RadioGroup, Switch, Slider, DatePicker, FileUpload
// @export-sub Radio

function omit(obj, keys) { var o = Object.assign({}, obj); keys.forEach(function (k) { delete o[k]; }); return o; }

// Label + control + hint/error, with ids wired for aria-describedby.
function Field(p) {
  return h("div", { className: cx("fw-field", p.className) },
    p.label ? h("label", { className: "fw-field__label", htmlFor: p.id, id: p.id + "-label" }, p.label,
      p.required ? h("span", { className: "fw-field__req" }, " (required)") : null) : null,
    p.children,
    p.error ? h("p", { className: "fw-field__error", id: p.id + "-error" }, h(Icon, { name: "circle-alert", size: 16 }), h("span", null, p.error))
      : p.hint ? h("p", { className: "fw-field__hint", id: p.id + "-hint" }, p.hint) : null
  );
}
function described(id, p) { return p.error ? id + "-error" : p.hint ? id + "-hint" : undefined; }

var TextField = React.forwardRef(function TextField(props, ref) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var show = React.useState(false);
  var type = props.type === "password" && show[0] ? "text" : (props.type || "text");
  var rest = omit(props, ["label", "hint", "error", "iconStart", "prefix", "suffix", "className", "size", "type", "id"]);
  return h(Field, { id: id, label: props.label, hint: props.hint, error: props.error, required: props.required, className: props.className },
    h("div", { className: cx("fw-text-field__box", props.size === "lg" && "fw-text-field__box--lg", props.error && "fw-text-field--error", props.disabled && "fw-text-field--disabled", props.readOnly && "fw-text-field--readonly") },
      props.iconStart ? h(Icon, { name: props.iconStart, size: 20, className: "fw-field__icon" }) : null,
      props.prefix ? h("span", { className: "fw-field__affix" }, props.prefix) : null,
      h("input", Object.assign({}, rest, { ref: ref, id: id, type: type, className: "fw-input", "aria-invalid": props.error ? true : undefined, "aria-describedby": described(id, props) })),
      props.suffix ? h("span", { className: "fw-field__affix" }, props.suffix) : null,
      props.type === "password" ? h("button", { type: "button", className: "fw-field__reveal", "aria-label": show[0] ? "Hide password" : "Show password", "aria-pressed": show[0], onClick: function () { show[1](!show[0]); } }, h(Icon, { name: show[0] ? "eye-off" : "eye", size: 20 })) : null
    ));
});

var TextArea = React.forwardRef(function TextArea(props, ref) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var st = useControlled(props.value, props.defaultValue || "", null);
  var rest = omit(props, ["label", "hint", "error", "className", "value", "defaultValue", "onChange", "id"]);
  var count = props.maxLength ? h("span", { className: "fw-text-area__count", "aria-live": "polite" }, (st[0] || "").length + " / " + props.maxLength) : null;
  return h(Field, { id: id, label: props.label, hint: props.hint, error: props.error, required: props.required, className: props.className },
    h("div", { className: cx("fw-text-area__box", props.error && "fw-text-area--error", props.disabled && "fw-text-area--disabled") },
      h("textarea", Object.assign({ rows: 4 }, rest, { ref: ref, id: id, className: "fw-input fw-input--multiline", value: st[0], "aria-invalid": props.error ? true : undefined, "aria-describedby": described(id, props),
        onChange: function (e) { st[1](e.target.value); if (props.onChange) props.onChange(e); } }))),
    count);
});

// Select: a select-only combobox (WAI-ARIA APG) so the popup matches Combobox and Menu.
function Select(props) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var options = (props.options || []).map(function (o) { return typeof o === "string" ? { value: o, label: o } : o; });
  var sel = useControlled(props.value, props.defaultValue != null ? props.defaultValue : null, props.onChange);
  var open = React.useState(!!props.defaultOpen);
  var selIndex = options.findIndex(function (o) { return o.value === sel[0]; });
  var active = React.useState(Math.max(0, selIndex));
  var wrap = React.useRef(null), list = React.useRef(null), typed = React.useRef({ q: "", t: 0 });
  var listId = id + "-list";
  var current = options[selIndex];
  useClickOutside(wrap, React.useCallback(function () { open[1](false); }, []), open[0]);
  React.useEffect(function () {
    if (!open[0] || !list.current) return;
    var el = list.current.querySelector("#" + listId + "-" + active[0]);
    if (el && el.scrollIntoView) el.scrollIntoView({ block: "nearest" });
  }, [open[0], active[0]]);
  function enabledFrom(i, step) {
    for (var k = i; k >= 0 && k < options.length; k += step) if (!options[k].disabled) return k;
    return active[0];
  }
  function openAt(i) { active[1](i < 0 ? enabledFrom(0, 1) : i); open[1](true); }
  function choose(i) { var o = options[i]; if (!o || o.disabled) return; sel[1](o.value); open[1](false); }
  function onKey(e) {
    var k = e.key;
    if (!open[0]) {
      if (k === "ArrowDown" || k === "ArrowUp" || k === "Enter" || k === " ") { e.preventDefault(); openAt(selIndex); }
      return;
    }
    if (k === "ArrowDown") { e.preventDefault(); active[1](enabledFrom(active[0] + 1, 1)); }
    else if (k === "ArrowUp") { e.preventDefault(); active[1](enabledFrom(active[0] - 1, -1)); }
    else if (k === "Home") { e.preventDefault(); active[1](enabledFrom(0, 1)); }
    else if (k === "End") { e.preventDefault(); active[1](enabledFrom(options.length - 1, -1)); }
    else if (k === "Enter" || k === " ") { e.preventDefault(); choose(active[0]); }
    else if (k === "Escape") { e.preventDefault(); open[1](false); }
    else if (k === "Tab") { choose(active[0]); }
    else if (k.length === 1 && /\S/.test(k)) {
      var now = Date.now(); typed.current.q = (now - typed.current.t > 600 ? "" : typed.current.q) + k.toLowerCase(); typed.current.t = now;
      var hit = options.findIndex(function (o) { return !o.disabled && o.label.toLowerCase().indexOf(typed.current.q) === 0; });
      if (hit !== -1) active[1](hit);
    }
  }
  return h(Field, { id: id, label: props.label, hint: props.hint, error: props.error, required: props.required, className: props.className },
    h("div", { ref: wrap, className: "fw-select" },
      h("button", { type: "button", id: id, role: "combobox", disabled: props.disabled,
        "aria-haspopup": "listbox", "aria-expanded": open[0], "aria-controls": listId,
        "aria-labelledby": id + "-label " + id, "aria-activedescendant": open[0] ? listId + "-" + active[0] : undefined,
        "aria-invalid": props.error ? true : undefined, "aria-describedby": described(id, props), "aria-required": props.required || undefined,
        className: cx("fw-select__box", props.error && "fw-select--error", props.disabled && "fw-select--disabled"),
        onClick: function () { open[0] ? open[1](false) : openAt(selIndex); }, onKeyDown: onKey },
        current ? h("span", { className: "fw-select__value" }, current.label) : h("span", { className: "fw-select__placeholder" }, props.placeholder || "Choose an option"),
        h(Icon, { name: "chevron-down", size: 20, className: "fw-select__chevron" })),
      props.name ? h("input", { type: "hidden", name: props.name, value: sel[0] == null ? "" : sel[0] }) : null,
      open[0] ? h("ul", { ref: list, id: listId, role: "listbox", tabIndex: -1, className: "fw-listbox", "aria-labelledby": id + "-label" },
        options.map(function (o, i) {
          return h("li", { key: o.value, id: listId + "-" + i, role: "option", "aria-selected": o.value === sel[0], "aria-disabled": o.disabled || undefined,
            className: cx("fw-listbox__option", i === active[0] && "is-active"),
            onMouseDown: function (e) { e.preventDefault(); choose(i); }, onMouseEnter: function () { if (!o.disabled) active[1](i); } },
            h("span", null, o.label), o.description ? h("span", { className: "fw-listbox__desc" }, o.description) : null,
            o.value === sel[0] ? h(Icon, { name: "check", size: 16, className: "fw-listbox__check" }) : null);
        })) : null));
}

function Combobox(props) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var options = (props.options || []).map(function (o) { return typeof o === "string" ? { value: o, label: o } : o; });
  var sel = useControlled(props.value, props.defaultValue || null, props.onChange);
  var selected = options.filter(function (o) { return o.value === sel[0]; })[0];
  var q = React.useState(props.defaultQuery != null ? props.defaultQuery : selected ? selected.label : "");
  var open = React.useState(!!props.defaultOpen);
  var active = React.useState(0);
  var wrap = React.useRef(null);
  var shown = options.filter(function (o) { return !q[0] || (selected && q[0] === selected.label) || o.label.toLowerCase().indexOf(q[0].toLowerCase()) !== -1; });
  useClickOutside(wrap, React.useCallback(function () { open[1](false); }, []), open[0]);
  function choose(o) { sel[1](o.value); q[1](o.label); open[1](false); }
  function onKey(e) {
    if (e.key === "ArrowDown") { e.preventDefault(); if (!open[0]) open[1](true); active[1](Math.min(active[0] + 1, shown.length - 1)); }
    else if (e.key === "ArrowUp") { e.preventDefault(); active[1](Math.max(active[0] - 1, 0)); }
    else if (e.key === "Enter" && open[0] && shown[active[0]]) { e.preventDefault(); choose(shown[active[0]]); }
    else if (e.key === "Escape") { open[1](false); }
  }
  var listId = id + "-list";
  return h(Field, { id: id, label: props.label, hint: props.hint, error: props.error, required: props.required, className: props.className },
    h("div", { ref: wrap, className: "fw-combobox" },
      h("div", { className: cx("fw-combobox__box", props.error && "fw-combobox--error", props.disabled && "fw-combobox--disabled") },
        h(Icon, { name: "search", size: 20, className: "fw-field__icon" }),
        h("input", { id: id, className: "fw-input", role: "combobox", "aria-expanded": open[0], "aria-controls": listId, "aria-autocomplete": "list",
          "aria-activedescendant": open[0] && shown[active[0]] ? listId + "-" + active[0] : undefined, "aria-invalid": props.error ? true : undefined, "aria-describedby": described(id, props),
          placeholder: props.placeholder, disabled: props.disabled, value: q[0], autoComplete: "off",
          onChange: function (e) { q[1](e.target.value); open[1](true); active[1](0); }, onKeyDown: onKey, onFocus: function () { open[1](true); } }),
        h("button", { type: "button", tabIndex: -1, className: "fw-combobox__toggle", "aria-label": "Show options", onClick: function () { open[1](!open[0]); }, disabled: props.disabled }, h(Icon, { name: "chevron-down", size: 20 }))),
      open[0] ? h("ul", { id: listId, role: "listbox", className: "fw-listbox", "aria-labelledby": id + "-label" },
        shown.length ? shown.map(function (o, i) {
          return h("li", { key: o.value, id: listId + "-" + i, role: "option", "aria-selected": o.value === sel[0], className: cx("fw-listbox__option", i === active[0] && "is-active"),
            onMouseDown: function (e) { e.preventDefault(); choose(o); }, onMouseEnter: function () { active[1](i); } },
            h("span", null, o.label), o.description ? h("span", { className: "fw-listbox__desc" }, o.description) : null,
            o.value === sel[0] ? h(Icon, { name: "check", size: 16, className: "fw-listbox__check" }) : null);
        }) : h("li", { className: "fw-listbox__empty", role: "presentation" }, props.emptyText || "No matches. Try another name.")) : null));
}

var Checkbox = React.forwardRef(function Checkbox(props, ref) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var inner = React.useRef(null);
  React.useImperativeHandle(ref, function () { return inner.current; });
  React.useEffect(function () { if (inner.current) inner.current.indeterminate = !!props.indeterminate; }, [props.indeterminate]);
  var rest = omit(props, ["label", "description", "error", "indeterminate", "className", "id"]);
  return h("div", { className: cx("fw-checkbox", props.error && "fw-checkbox--error", props.disabled && "is-disabled", props.className) },
    h("span", { className: "fw-checkbox__control" },
      h("input", Object.assign({}, rest, { ref: inner, id: id, type: "checkbox", className: "fw-checkbox__input", "aria-invalid": props.error ? true : undefined, "aria-describedby": props.description || props.error ? id + "-desc" : undefined })),
      h("span", { className: "fw-checkbox__box", "aria-hidden": true }, h(Icon, { name: props.indeterminate ? "minus" : "check", size: 16 }))),
    h("span", { className: "fw-checkbox__text" },
      h("label", { htmlFor: id, className: "fw-checkbox__label" }, props.label),
      props.error ? h("span", { id: id + "-desc", className: "fw-field__error" }, h(Icon, { name: "circle-alert", size: 16 }), props.error)
        : props.description ? h("span", { id: id + "-desc", className: "fw-checkbox__desc" }, props.description) : null));
});

function Radio(props) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var rest = omit(props, ["label", "description", "className", "id"]);
  return h("div", { className: cx("fw-radio", props.disabled && "is-disabled", props.className) },
    h("span", { className: "fw-radio__control" },
      h("input", Object.assign({}, rest, { id: id, type: "radio", className: "fw-radio__input", "aria-describedby": props.description ? id + "-desc" : undefined })),
      h("span", { className: "fw-radio__dot", "aria-hidden": true })),
    h("span", { className: "fw-checkbox__text" },
      h("label", { htmlFor: id, className: "fw-checkbox__label" }, props.label),
      props.description ? h("span", { id: id + "-desc", className: "fw-checkbox__desc" }, props.description) : null));
}

function RadioGroup(props) {
  var autoId = React.useId(), name = props.name || "fw" + autoId.replace(/:/g, "");
  var st = useControlled(props.value, props.defaultValue, props.onChange);
  var options = (props.options || []).map(function (o) { return typeof o === "string" ? { value: o, label: o } : o; });
  return h("fieldset", { className: cx("fw-radio-group", props.orientation === "horizontal" && "fw-radio-group--horizontal", props.error && "fw-radio-group--error", props.className), "aria-invalid": props.error ? true : undefined },
    h("legend", { className: "fw-field__label" }, props.label, props.required ? h("span", { className: "fw-field__req" }, " (required)") : null),
    h("div", { className: "fw-radio-group__options" }, options.map(function (o) {
      return h(Radio, { key: o.value, name: name, value: o.value, label: o.label, description: o.description, disabled: props.disabled || o.disabled, checked: st[0] === o.value, onChange: function () { st[1](o.value); } });
    })),
    props.error ? h("p", { className: "fw-field__error" }, h(Icon, { name: "circle-alert", size: 16 }), props.error) : props.hint ? h("p", { className: "fw-field__hint" }, props.hint) : null);
}

function Switch(props) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var st = useControlled(props.checked, !!props.defaultChecked, props.onChange);
  return h("div", { className: cx("fw-switch", props.disabled && "is-disabled", props.className) },
    h("button", { type: "button", id: id, role: "switch", "aria-checked": !!st[0], disabled: props.disabled, className: "fw-switch__track", "aria-describedby": props.description ? id + "-desc" : undefined,
      onClick: function () { st[1](!st[0]); } }, h("span", { className: "fw-switch__thumb" })),
    h("span", { className: "fw-checkbox__text" },
      h("label", { htmlFor: id, className: "fw-checkbox__label" }, props.label),
      props.description ? h("span", { id: id + "-desc", className: "fw-checkbox__desc" }, props.description) : null));
}

function Slider(props) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var min = props.min != null ? props.min : 0, max = props.max != null ? props.max : 100;
  var st = useControlled(props.value, props.defaultValue != null ? props.defaultValue : min, props.onChange);
  var pct = ((st[0] - min) / (max - min)) * 100;
  var fmt = props.formatValue || function (v) { return String(v); };
  return h("div", { className: cx("fw-slider", props.disabled && "fw-slider--disabled", props.className) },
    h("div", { className: "fw-slider__head" },
      h("label", { htmlFor: id, className: "fw-field__label" }, props.label),
      h("output", { htmlFor: id, className: "fw-slider__value" }, fmt(st[0]))),
    h("div", { className: "fw-slider__rail" },
      h("span", { className: "fw-slider__track", "aria-hidden": true }, h("span", { className: "fw-slider__fill", style: { width: pct + "%" } })),
      h("input", { id: id, type: "range", className: "fw-slider__input", min: min, max: max, step: props.step || 1, value: st[0], disabled: props.disabled,
        "aria-valuetext": fmt(st[0]), onChange: function (e) { st[1](Number(e.target.value)); } })),
    props.marks ? h("div", { className: "fw-slider__marks", "aria-hidden": true }, props.marks.map(function (m) { return h("span", { key: m }, fmt(m)); })) : null);
}

// ---- DatePicker ----
function iso(d) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
function parseIso(s) { if (!s) return null; var p = s.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
function addDays(d, n) { var x = new Date(d); x.setDate(x.getDate() + n); return x; }

function DatePicker(props) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var locale = props.locale || "en-US";
  var st = useControlled(props.value, props.defaultValue || null, props.onChange);
  var selected = parseIso(st[0]);
  var open = React.useState(!!props.defaultOpen);
  var focus = React.useState(selected || parseIso(props.today) || new Date());
  var wrap = React.useRef(null), grid = React.useRef(null);
  var min = parseIso(props.min), max = parseIso(props.max), today = parseIso(props.today) || new Date();
  var view = focus[0];
  var close = React.useCallback(function () { open[1](false); }, []);
  useClickOutside(wrap, close, open[0]);
  useEscape(close, open[0]);
  React.useEffect(function () { if (open[0] && grid.current && props.autoFocus !== false && !props.defaultOpen) { var b = grid.current.querySelector('[tabindex="0"]'); if (b) b.focus(); } }, [open[0], iso(view)]);
  function out(d) { return (min && d < min) || (max && d > max); }
  function pick(d) { if (out(d)) return; st[1](iso(d)); open[1](false); }
  function onKey(e) {
    var map = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 };
    if (map[e.key]) { e.preventDefault(); focus[1](addDays(view, map[e.key])); }
    else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(view); }
  }
  var first = new Date(view.getFullYear(), view.getMonth(), 1);
  var start = addDays(first, -first.getDay());
  var weeks = [];
  for (var w = 0; w < 6; w++) { var row = []; for (var d = 0; d < 7; d++) row.push(addDays(start, w * 7 + d)); weeks.push(row); }
  var dayNames = [0, 1, 2, 3, 4, 5, 6].map(function (i) { return new Intl.DateTimeFormat(locale, { weekday: "short" }).format(addDays(start, i)); });
  var label = selected ? new Intl.DateTimeFormat(locale, { weekday: "short", month: "short", day: "numeric", year: "numeric" }).format(selected) : null;
  return h(Field, { id: id, label: props.label, hint: props.hint, error: props.error, required: props.required, className: props.className },
    h("div", { ref: wrap, className: "fw-date-picker" },
      h("button", { type: "button", id: id, className: cx("fw-date-picker__box", props.error && "fw-date-picker--error"), disabled: props.disabled, "aria-haspopup": "dialog", "aria-expanded": open[0],
        "aria-invalid": props.error ? true : undefined, "aria-describedby": described(id, props), onClick: function () { open[1](!open[0]); } },
        h(Icon, { name: "calendar", size: 20, className: "fw-field__icon" }),
        h("span", { className: label ? "fw-date-picker__value" : "fw-date-picker__placeholder" }, label || props.placeholder || "Choose a date")),
      open[0] ? h("div", { className: "fw-date-picker__panel", role: "dialog", "aria-label": "Choose a date" },
        h("div", { className: "fw-date-picker__head" },
          h(NS.IconButton, { icon: "chevron-left", label: "Previous month", size: "sm", tooltip: false, onClick: function () { focus[1](new Date(view.getFullYear(), view.getMonth() - 1, 1)); } }),
          h("span", { className: "fw-date-picker__month", "aria-live": "polite" }, new Intl.DateTimeFormat(locale, { month: "long", year: "numeric" }).format(view)),
          h(NS.IconButton, { icon: "chevron-right", label: "Next month", size: "sm", tooltip: false, onClick: function () { focus[1](new Date(view.getFullYear(), view.getMonth() + 1, 1)); } })),
        h("table", { ref: grid, role: "grid", className: "fw-date-picker__grid", onKeyDown: onKey },
          h("thead", null, h("tr", null, dayNames.map(function (n) { return h("th", { key: n, scope: "col", abbr: n }, n.slice(0, 2)); }))),
          h("tbody", null, weeks.map(function (row, i) {
            return h("tr", { key: i }, row.map(function (d) {
              var isSel = selected && iso(d) === iso(selected), isFocus = iso(d) === iso(view), other = d.getMonth() !== view.getMonth();
              return h("td", { key: iso(d), role: "gridcell", "aria-selected": isSel || undefined },
                h("button", { type: "button", tabIndex: isFocus ? 0 : -1, disabled: out(d),
                  "aria-label": new Intl.DateTimeFormat(locale, { weekday: "long", month: "long", day: "numeric" }).format(d) + (iso(d) === iso(today) ? ", today" : ""),
                  "aria-current": iso(d) === iso(today) ? "date" : undefined,
                  className: cx("fw-date-picker__day", isSel && "is-selected", other && "is-outside", iso(d) === iso(today) && "is-today"),
                  onClick: function () { pick(d); } }, d.getDate()));
            }));
          })))) : null));
}

function formatBytes(n) { return n < 1024 ? n + " B" : n < 1048576 ? Math.round(n / 1024) + " KB" : (n / 1048576).toFixed(1) + " MB"; }

function FileUpload(props) {
  var autoId = React.useId(), id = props.id || "fw" + autoId.replace(/:/g, "");
  var drag = React.useState(false);
  var files = props.files || [];
  function take(list) { if (props.onFiles) props.onFiles(Array.prototype.slice.call(list)); }
  return h("div", { className: cx("fw-file-upload", props.className) },
    h("span", { className: "fw-field__label", id: id + "-label" }, props.label),
    h("div", { className: cx("fw-file-upload__zone", drag[0] && "is-dragover", props.error && "fw-file-upload--error", props.disabled && "fw-file-upload--disabled"),
      onDragOver: function (e) { e.preventDefault(); drag[1](true); }, onDragLeave: function () { drag[1](false); },
      onDrop: function (e) { e.preventDefault(); drag[1](false); take(e.dataTransfer.files); } },
      h(Icon, { name: "upload", size: 24, className: "fw-file-upload__icon" }),
      h("span", { className: "fw-file-upload__text" }, props.prompt || "Drag files here, or"),
      h("label", { className: "fw-button fw-button--secondary fw-button--sm fw-file-upload__button", htmlFor: id }, "Choose files"),
      h("input", { id: id, type: "file", className: "fw-sr-only", accept: props.accept, multiple: props.multiple, disabled: props.disabled, "aria-describedby": id + "-hint",
        onChange: function (e) { take(e.target.files); } }),
      h("span", { id: id + "-hint", className: "fw-field__hint" }, props.hint)),
    props.error ? h("p", { className: "fw-field__error" }, h(Icon, { name: "circle-alert", size: 16 }), props.error) : null,
    files.length ? h("ul", { className: "fw-file-upload__list", "aria-label": "Uploaded files" }, files.map(function (f) {
      var done = f.progress == null || f.progress >= 100;
      return h("li", { key: f.name, className: cx("fw-file-upload__item", f.error && "has-error") },
        h(Icon, { name: f.error ? "circle-alert" : done ? "circle-check" : "upload", size: 20, className: "fw-file-upload__status" }),
        h("div", { className: "fw-file-upload__meta" },
          h("span", { className: "fw-file-upload__name" }, f.name),
          h("span", { className: "fw-file-upload__size" }, f.error ? f.error : done ? formatBytes(f.size) : "Uploading, " + f.progress + "%"),
          !done && !f.error && NS.ProgressBar ? h(NS.ProgressBar, { value: f.progress, label: "Uploading " + f.name, hideLabel: true, size: "sm" }) : null),
        h(NS.IconButton, { icon: "x", size: "sm", label: "Remove " + f.name, onClick: function () { if (props.onRemove) props.onRemove(f); } }));
    })) : null);
}

NS.TextField = TextField; NS.TextArea = TextArea; NS.Select = Select; NS.Combobox = Combobox;
NS.Checkbox = Checkbox; NS.RadioGroup = RadioGroup; NS.Radio = Radio; NS.Switch = Switch;
NS.Slider = Slider; NS.DatePicker = DatePicker; NS.FileUpload = FileUpload;
