// Shared helpers for every component file. Copied to <dir>/src/runtime.js.
// In scope here and in every component file: React, NS (the namespace object), ICONS.
// Component files are classic JS (no JSX, no import): use h(...) = React.createElement.
// @export Icon

var h = React.createElement;
var Fragment = React.Fragment;

function cx() {
  var out = [];
  for (var i = 0; i < arguments.length; i++) if (arguments[i]) out.push(arguments[i]);
  return out.join(" ");
}

// Controlled-or-uncontrolled state: useControlled(props.value, props.defaultValue, props.onChange)
function useControlled(value, defaultValue, onChange) {
  var st = React.useState(defaultValue);
  var isControlled = value !== undefined;
  var current = isControlled ? value : st[0];
  var set = React.useCallback(function (next) {
    if (!isControlled) st[1](next);
    if (onChange) onChange(next);
  }, [isControlled, onChange]);
  return [current, set];
}

function useEscape(handler, active) {
  React.useEffect(function () {
    if (!active) return;
    function onKey(e) { if (e.key === "Escape") handler(e); }
    document.addEventListener("keydown", onKey);
    return function () { document.removeEventListener("keydown", onKey); };
  }, [active, handler]);
}

function useClickOutside(ref, handler, active) {
  React.useEffect(function () {
    if (!active) return;
    function onDown(e) { if (ref.current && !ref.current.contains(e.target)) handler(e); }
    document.addEventListener("mousedown", onDown);
    return function () { document.removeEventListener("mousedown", onDown); };
  }, [active, handler]);
}

// Libraries the system is built on (components/lib/*.js, loaded before this bundle).
// lib("RadixTooltip") returns the global or throws naming the missing file.
var LIB_FILES = { RadixNavigationMenu: "radix-navigation-menu.js", RadixTooltip: "radix-tooltip.js", Vaul: "vaul.js", TanStackTable: "tanstack-react-table.js" };
function lib(name) {
  var g = window[name];
  if (!g) throw new Error("Load components/lib/" + LIB_FILES[name] + " before components/bundle.js (it defines window." + name + ")");
  return g;
}

var FOCUSABLE = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';

// Moves focus into ref on open, keeps Tab inside it, restores focus on close.
function useFocusTrap(ref, active) {
  React.useEffect(function () {
    if (!active || !ref.current) return;
    var prev = document.activeElement;
    var node = ref.current;
    var first = node.querySelector(FOCUSABLE);
    (first || node).focus({ preventScroll: true });
    function onKey(e) {
      if (e.key !== "Tab") return;
      var items = node.querySelectorAll(FOCUSABLE);
      if (!items.length) return;
      var a = items[0], z = items[items.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    }
    node.addEventListener("keydown", onKey);
    return function () {
      node.removeEventListener("keydown", onKey);
      if (prev && prev.focus) prev.focus({ preventScroll: true });
    };
  }, [active]);
}

// Icon: an entry of ICONS (built from project/assets/Icons/*.svg).
// Decorative by default (aria-hidden); pass `label` when the icon alone carries meaning.
function Icon(props) {
  var def = ICONS[props.name];
  if (!def) return null;
  var size = props.size || 20;
  var a = def.a || {};
  return h("svg", {
    className: cx("fw-icon", props.className),
    width: size, height: size,
    viewBox: a.viewBox || "0 0 24 24",
    fill: a.fill || "none",
    stroke: "currentColor",
    strokeWidth: a["stroke-width"] || 2,
    strokeLinecap: a["stroke-linecap"] || "round",
    strokeLinejoin: a["stroke-linejoin"] || "round",
    role: props.label ? "img" : undefined,
    "aria-label": props.label || undefined,
    "aria-hidden": props.label ? undefined : true,
    focusable: "false",
    dangerouslySetInnerHTML: { __html: def.d }
  });
}
Icon.names = Object.keys(ICONS);
NS.Icon = Icon;
