// Data display: Card, Table, Badge, Tag, Avatar, AvatarGroup, Accordion, Divider
// @export Card, Table, Badge, Tag, Avatar, Accordion, Divider
// @export-sub AvatarGroup

function Card(props) {
  var interactive = !!(props.href || props.onClick);
  var Title = props.titleAs || "h3";
  return h("article", { className: cx("fw-card", "fw-card--" + (props.variant || "outlined"), interactive && "fw-card--interactive", props.className) },
    props.media ? h("div", { className: "fw-card__media" }, props.media) : null,
    h("div", { className: "fw-card__body" },
      props.eyebrow ? h("p", { className: "fw-card__eyebrow" }, props.eyebrow) : null,
      props.title ? h(Title, { className: "fw-card__title" },
        interactive ? h(props.href ? "a" : "button", { href: props.href, type: props.href ? undefined : "button", onClick: props.onClick, className: "fw-card__link" }, props.title) : props.title) : null,
      props.children ? h("div", { className: "fw-card__content" }, props.children) : null),
    props.footer ? h("div", { className: "fw-card__footer" }, props.footer) : null);
}

function Table(props) {
  var cols = props.columns || [], rows = props.rows || [];
  var rowKey = props.rowKey || "id";
  var sel = props.selected || [];
  var allSel = rows.length > 0 && rows.every(function (r) { return sel.indexOf(r[rowKey]) !== -1; });
  var someSel = !allSel && rows.some(function (r) { return sel.indexOf(r[rowKey]) !== -1; });
  function toggle(id) { if (!props.onSelectChange) return; props.onSelectChange(sel.indexOf(id) === -1 ? sel.concat([id]) : sel.filter(function (x) { return x !== id; })); }
  return h("div", { className: cx("fw-table", props.density === "compact" && "fw-table--compact", props.className) },
    h("table", { className: "fw-table__el" },
      props.caption ? h("caption", { className: "fw-table__caption" }, props.caption) : null,
      h("thead", null, h("tr", null,
        props.selectable ? h("th", { className: "fw-table__check", scope: "col" }, h(NS.Checkbox, { label: h("span", { className: "fw-sr-only" }, "Select all rows"), checked: allSel, indeterminate: someSel,
          onChange: function () { if (props.onSelectChange) props.onSelectChange(allSel ? [] : rows.map(function (r) { return r[rowKey]; })); } })) : null,
        cols.map(function (c) {
          var sorted = props.sortKey === c.key;
          var ariaSort = sorted ? (props.sortDir === "desc" ? "descending" : "ascending") : c.sortable ? "none" : undefined;
          return h("th", { key: c.key, scope: "col", "aria-sort": ariaSort, className: cx(c.align === "end" && "is-end"), style: c.width ? { width: c.width } : null },
            c.sortable ? h("button", { type: "button", className: cx("fw-table__sort", sorted && "is-sorted"), onClick: function () { if (props.onSort) props.onSort(c.key, sorted && props.sortDir === "asc" ? "desc" : "asc"); } },
              c.header, h(Icon, { name: sorted && props.sortDir === "desc" ? "chevron-down" : "chevron-up", size: 16 })) : c.header);
        }))),
      h("tbody", null, rows.length ? rows.map(function (r) {
        var isSel = sel.indexOf(r[rowKey]) !== -1;
        return h("tr", { key: r[rowKey], className: cx(isSel && "is-selected"), "aria-selected": props.selectable ? isSel : undefined },
          props.selectable ? h("td", { className: "fw-table__check" }, h(NS.Checkbox, { label: h("span", { className: "fw-sr-only" }, "Select " + (r[cols[0].key] || "row")), checked: isSel, onChange: function () { toggle(r[rowKey]); } })) : null,
          cols.map(function (c) { return h("td", { key: c.key, className: cx(c.align === "end" && "is-end") }, c.render ? c.render(r) : r[c.key]); }));
      }) : h("tr", null, h("td", { colSpan: cols.length + (props.selectable ? 1 : 0), className: "fw-table__empty" }, props.empty || "Nothing here yet.")))));
}

function Badge(props) {
  var tone = props.tone || "neutral";
  return h("span", { className: cx("fw-badge", "fw-badge--" + tone, props.className) },
    props.dot ? h("span", { className: "fw-badge__dot", "aria-hidden": true }) : null,
    props.icon ? h(Icon, { name: props.icon, size: 16 }) : null, props.children);
}

function Tag(props) {
  var content = [props.icon ? h(Icon, { key: "i", name: props.icon, size: 16 }) : null, h("span", { key: "l" }, props.children)];
  if (props.onClick || props.selected != null) {
    return h("button", { type: "button", "aria-pressed": !!props.selected, disabled: props.disabled, onClick: props.onClick, className: cx("fw-tag", "fw-tag--selectable", props.selected && "is-selected", props.className) },
      props.selected ? h(Icon, { name: "check", size: 16 }) : null, content);
  }
  return h("span", { className: cx("fw-tag", props.className) }, content,
    props.onRemove ? h("button", { type: "button", className: "fw-tag__remove", "aria-label": "Remove " + (props.removeLabel || props.children), onClick: props.onRemove, disabled: props.disabled }, h(Icon, { name: "x", size: 16 })) : null);
}

function initials(name) { return (name || "?").split(/\s+/).filter(Boolean).slice(0, 2).map(function (p) { return p[0].toUpperCase(); }).join(""); }
function Avatar(props) {
  var broken = React.useState(false);
  var size = props.size || "md";
  return h("span", { className: cx("fw-avatar", "fw-avatar--" + size, props.className), role: "img", "aria-label": props.name + (props.status ? ", " + props.status : "") },
    props.src && !broken[0] ? h("img", { src: props.src, alt: "", onError: function () { broken[1](true); } }) : h("span", { className: "fw-avatar__initials", "aria-hidden": true }, initials(props.name)),
    props.status ? h("span", { className: cx("fw-avatar__status", "fw-avatar__status--" + (props.status === "online" ? "online" : "away")), "aria-hidden": true }) : null);
}
function AvatarGroup(props) {
  var people = props.people || [], max = props.max || 4;
  var shown = people.slice(0, max), rest = people.length - shown.length;
  return h("span", { className: "fw-avatar-group", role: "group", "aria-label": props.label || people.length + " people" },
    shown.map(function (p) { return h(Avatar, { key: p.name, name: p.name, src: p.src, size: props.size || "sm" }); }),
    rest > 0 ? h("span", { className: cx("fw-avatar", "fw-avatar--" + (props.size || "sm"), "fw-avatar--more"), role: "img", "aria-label": rest + " more" }, h("span", { "aria-hidden": true }, "+" + rest)) : null);
}

function Accordion(props) {
  var autoId = React.useId(), base = "fw" + autoId.replace(/:/g, "");
  var open = React.useState(props.defaultOpen || []);
  function flip(id) {
    var isOpen = open[0].indexOf(id) !== -1;
    open[1](isOpen ? open[0].filter(function (x) { return x !== id; }) : props.multiple ? open[0].concat([id]) : [id]);
  }
  return h("div", { className: cx("fw-accordion", props.className) }, (props.items || []).map(function (it) {
    var isOpen = open[0].indexOf(it.id) !== -1;
    var Heading = props.headingAs || "h3";
    return h("div", { key: it.id, className: "fw-accordion__item" },
      h(Heading, { className: "fw-accordion__heading" },
        h("button", { type: "button", id: base + "-btn-" + it.id, "aria-expanded": isOpen, "aria-controls": base + "-panel-" + it.id, disabled: it.disabled, className: "fw-accordion__trigger", onClick: function () { flip(it.id); } },
          h("span", null, it.title), h(Icon, { name: "chevron-down", size: 20, className: "fw-accordion__chevron" }))),
      h("div", { id: base + "-panel-" + it.id, role: "region", "aria-labelledby": base + "-btn-" + it.id, hidden: !isOpen, className: "fw-accordion__panel" }, it.content));
  }));
}

function Divider(props) {
  var vertical = props.orientation === "vertical";
  if (props.label) return h("div", { role: "separator", className: "fw-divider fw-divider--label" }, h("span", null, props.label));
  return h(vertical ? "span" : "hr", { role: vertical ? "separator" : undefined, "aria-orientation": vertical ? "vertical" : undefined, className: cx("fw-divider", vertical && "fw-divider--vertical", props.className) });
}

NS.Card = Card; NS.Table = Table; NS.Badge = Badge; NS.Tag = Tag; NS.Avatar = Avatar; NS.AvatarGroup = AvatarGroup; NS.Accordion = Accordion; NS.Divider = Divider;
