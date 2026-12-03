// Overlays: Dialog, Drawer, Tooltip, Popover
// @export Dialog, Drawer, Tooltip, Popover

function Layer(props, kind) {
  var autoId = React.useId(), id = "fw" + autoId.replace(/:/g, "");
  var panel = React.useRef(null);
  var onClose = props.onClose || function () {};
  useFocusTrap(panel, !!props.open);
  useEscape(React.useCallback(function () { onClose(); }, [onClose]), !!props.open);
  if (!props.open) return null;
  var cls = kind === "dialog" ? cx("fw-dialog", "fw-dialog--" + (props.size || "md")) : cx("fw-drawer", "fw-drawer--" + (props.side || "right"));
  return h("div", { className: "fw-layer" },
    h("div", { className: "fw-layer__scrim", onClick: props.dismissible === false ? undefined : onClose, "aria-hidden": true }),
    h("div", { ref: panel, role: props.alert ? "alertdialog" : "dialog", "aria-modal": true, "aria-labelledby": id + "-title", "aria-describedby": props.description ? id + "-desc" : undefined, tabIndex: -1, className: cx(cls, props.className) },
      h("div", { className: "fw-layer__head" },
        h("h2", { id: id + "-title", className: "fw-layer__title" }, props.title),
        props.dismissible === false ? null : h(NS.IconButton, { icon: "x", label: "Close", size: "sm", tooltip: false, onClick: onClose })),
      props.description ? h("p", { id: id + "-desc", className: "fw-layer__desc" }, props.description) : null,
      props.children ? h("div", { className: "fw-layer__body" }, props.children) : null,
      props.footer ? h("div", { className: "fw-layer__foot" }, props.footer) : null));
}
function Dialog(props) { return Layer(props, "dialog"); }

// Drawer: shadcn/ui Drawer, built on vaul (Radix Dialog underneath: focus trap, Escape, scroll lock).
function Drawer(props) {
  var V = lib("Vaul").Drawer;
  var side = props.side || "right";
  var onClose = props.onClose || function () {};
  var dismissible = props.dismissible !== false;
  return h(V.Root, { open: !!props.open, onOpenChange: function (o) { if (!o) onClose(); }, direction: side, dismissible: dismissible },
    h(V.Portal, null,
      h(V.Overlay, { className: "fw-drawer__overlay" }),
      h(V.Content, Object.assign({ className: cx("fw-drawer", "fw-drawer--" + side, props.className) }, props.description ? {} : { "aria-describedby": undefined }),
        side === "bottom" ? h("div", { className: "fw-drawer__handle", "aria-hidden": true }) : null,
        h("div", { className: "fw-layer__head" },
          h(V.Title, { className: "fw-layer__title" }, props.title),
          dismissible ? h(V.Close, { asChild: true }, h(NS.IconButton, { icon: "x", label: "Close", size: "sm", tooltip: false })) : null),
        props.description ? h(V.Description, { className: "fw-layer__desc" }, props.description) : null,
        props.children ? h("div", { className: "fw-layer__body" }, props.children) : null,
        props.footer ? h("div", { className: "fw-layer__foot" }, props.footer) : null)));
}

// Tooltip: shadcn/ui Tooltip, built on Radix Tooltip (collision-aware placement, hover + focus, Escape).
function Tooltip(props) {
  var T = lib("RadixTooltip");
  return h(T.Provider, { delayDuration: props.delay != null ? props.delay : 300, skipDelayDuration: 200 },
    h(T.Root, { defaultOpen: props.defaultOpen, open: props.open, onOpenChange: props.onOpenChange },
      h(T.Trigger, { asChild: true }, props.children),
      h(T.Portal, null,
        h(T.Content, { side: props.placement || "top", sideOffset: 6, collisionPadding: 8, className: "fw-tooltip" },
          props.content,
          h(T.Arrow, { className: "fw-tooltip__arrow", width: 10, height: 5 })))));
}

function Popover(props) {
  var autoId = React.useId(), id = "fw" + autoId.replace(/:/g, "");
  var open = React.useState(!!props.defaultOpen);
  var wrap = React.useRef(null), panel = React.useRef(null), trig = React.useRef(null);
  var close = React.useCallback(function () { open[1](false); if (trig.current) trig.current.focus(); }, []);
  useEscape(close, open[0]);
  useClickOutside(wrap, React.useCallback(function () { open[1](false); }, []), open[0]);
  React.useEffect(function () { if (open[0] && !props.defaultOpen && panel.current) { var f = panel.current.querySelector(FOCUSABLE); (f || panel.current).focus(); } }, [open[0]]);
  var trigger = React.cloneElement(props.trigger, { ref: trig, "aria-expanded": open[0], "aria-controls": id, "aria-haspopup": "dialog", onClick: function () { open[1](!open[0]); } });
  return h("span", { ref: wrap, className: "fw-popover" }, trigger,
    open[0] ? h("div", { ref: panel, id: id, role: "dialog", "aria-label": props.label, tabIndex: -1, className: cx("fw-popover__panel", "fw-popover__panel--" + (props.placement || "bottom")) },
      props.title ? h("p", { className: "fw-popover__title" }, props.title) : null, props.children) : null);
}

NS.Dialog = Dialog; NS.Drawer = Drawer; NS.Tooltip = Tooltip; NS.Popover = Popover;
