// Actions: Button, IconButton, Link
// @export Button, IconButton, Link

var Button = React.forwardRef(function Button(props, ref) {
  var variant = props.variant || "secondary", size = props.size || "md";
  var loading = !!props.loading, disabled = props.disabled || loading;
  var rest = Object.assign({}, props);
  ["variant", "size", "loading", "iconStart", "iconEnd", "fullWidth", "className", "children"].forEach(function (k) { delete rest[k]; });
  return h("button", Object.assign({ type: "button" }, rest, {
    ref: ref,
    disabled: disabled,
    "aria-busy": loading || undefined,
    className: cx("fw-button", "fw-button--" + variant, "fw-button--" + size, props.fullWidth && "fw-button--full", loading && "is-loading", props.className)
  }),
    props.iconStart ? h(Icon, { name: props.iconStart, size: size === "sm" ? 16 : 20 }) : null,
    h("span", { className: "fw-button__label" }, props.children),
    props.iconEnd ? h(Icon, { name: props.iconEnd, size: size === "sm" ? 16 : 20 }) : null,
    loading ? h("span", { className: "fw-button__spinner", "aria-hidden": true }, NS.Spinner ? h(NS.Spinner, { size: "sm", decorative: true }) : null) : null
  );
});

var IconButton = React.forwardRef(function IconButton(props, ref) {
  var variant = props.variant || "ghost", size = props.size || "md";
  var rest = Object.assign({}, props);
  ["variant", "size", "icon", "label", "tooltip", "className"].forEach(function (k) { delete rest[k]; });
  var btn = h("button", Object.assign({ type: "button" }, rest, {
    ref: ref,
    "aria-label": props.label,
    className: cx("fw-icon-button", "fw-icon-button--" + variant, "fw-icon-button--" + size, props.className)
  }), h(Icon, { name: props.icon, size: size === "sm" ? 16 : 20 }));
  return props.tooltip === false || !NS.Tooltip ? btn : h(NS.Tooltip, { content: props.label }, btn);
});

function Link(props) {
  var rest = Object.assign({}, props);
  ["external", "standalone", "className", "children"].forEach(function (k) { delete rest[k]; });
  var ext = props.external ? { target: "_blank", rel: "noopener noreferrer" } : {};
  return h("a", Object.assign({}, rest, ext, { className: cx("fw-link", props.standalone && "fw-link--standalone", props.className) }),
    props.children,
    props.external ? h(Fragment, null, h(Icon, { name: "external-link", size: 16 }), h("span", { className: "fw-sr-only" }, " (opens in a new tab)")) : null,
    props.standalone && !props.external ? h(Icon, { name: "arrow-right", size: 16 }) : null
  );
}

NS.Button = Button;
NS.IconButton = IconButton;
NS.Link = Link;
