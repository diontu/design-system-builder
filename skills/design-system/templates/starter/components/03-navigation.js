// Navigation: Tabs, Breadcrumbs, Pagination, NavBar, SideNav, Stepper, Menu
// @export Tabs, Breadcrumbs, Pagination, NavBar, SideNav, Stepper, Menu

function Tabs(props) {
  var autoId = React.useId(), base = "fw" + autoId.replace(/:/g, "");
  var items = props.items || [];
  var st = useControlled(props.value, props.defaultValue || (items[0] && items[0].value), props.onChange);
  var refs = React.useRef({});
  function onKey(e, i) {
    var enabled = items.filter(function (t) { return !t.disabled; });
    var idx = enabled.indexOf(items[i]), next = null;
    if (e.key === "ArrowRight") next = enabled[(idx + 1) % enabled.length];
    else if (e.key === "ArrowLeft") next = enabled[(idx - 1 + enabled.length) % enabled.length];
    else if (e.key === "Home") next = enabled[0];
    else if (e.key === "End") next = enabled[enabled.length - 1];
    if (next) { e.preventDefault(); st[1](next.value); refs.current[next.value] && refs.current[next.value].focus(); }
  }
  var current = items.filter(function (t) { return t.value === st[0]; })[0];
  return h("div", { className: cx("fw-tabs", "fw-tabs--" + (props.variant || "line"), props.className) },
    h("div", { role: "tablist", "aria-label": props.label, className: "fw-tabs__list" }, items.map(function (t, i) {
      var sel = t.value === st[0];
      return h("button", { key: t.value, type: "button", role: "tab", id: base + "-tab-" + t.value, "aria-selected": sel, "aria-controls": base + "-panel-" + t.value,
        tabIndex: sel ? 0 : -1, disabled: t.disabled, className: "fw-tabs__tab", ref: function (el) { refs.current[t.value] = el; },
        onClick: function () { st[1](t.value); }, onKeyDown: function (e) { onKey(e, i); } },
        t.icon ? h(Icon, { name: t.icon, size: 16 }) : null, t.label,
        t.count != null ? h("span", { className: "fw-tabs__count" }, t.count) : null);
    })),
    current && current.content != null ? h("div", { role: "tabpanel", id: base + "-panel-" + current.value, "aria-labelledby": base + "-tab-" + current.value, tabIndex: 0, className: "fw-tabs__panel" }, current.content) : null);
}

function Breadcrumbs(props) {
  var items = props.items || [];
  var max = props.maxItems || 4;
  var shown = items.length > max ? [items[0], { ellipsis: true }].concat(items.slice(items.length - (max - 2))) : items;
  return h("nav", { "aria-label": props.label || "Breadcrumb", className: cx("fw-breadcrumbs", props.className) },
    h("ol", { className: "fw-breadcrumbs__list" }, shown.map(function (it, i) {
      var last = i === shown.length - 1;
      return h("li", { key: i, className: "fw-breadcrumbs__item" },
        it.ellipsis ? h("span", { className: "fw-breadcrumbs__ellipsis", "aria-label": "More levels" }, "…")
          : last ? h("span", { "aria-current": "page", className: "fw-breadcrumbs__current" }, it.label)
          : h("a", { href: it.href, className: "fw-breadcrumbs__link" }, it.label),
        last ? null : h(Icon, { name: "chevron-right", size: 16, className: "fw-breadcrumbs__sep" }));
    })));
}

function pageList(page, count) {
  if (count <= 7) return Array.from({ length: count }, function (_, i) { return i + 1; });
  var out = [1];
  var lo = Math.max(2, page - 1), hi = Math.min(count - 1, page + 1);
  if (page <= 3) { lo = 2; hi = 4; } else if (page >= count - 2) { lo = count - 3; hi = count - 1; }
  if (lo > 2) out.push("…a");
  for (var i = lo; i <= hi; i++) out.push(i);
  if (hi < count - 1) out.push("…b");
  out.push(count);
  return out;
}

function Pagination(props) {
  var st = useControlled(props.page, props.defaultPage || 1, props.onChange);
  var count = props.pageCount || 1, page = st[0];
  return h("nav", { "aria-label": props.label || "Pagination", className: cx("fw-pagination", props.className) },
    page > 1 ? h("button", { type: "button", className: "fw-pagination__step", onClick: function () { st[1](page - 1); } }, h(Icon, { name: "chevron-left", size: 16 }), h("span", null, "Previous")) : null,
    h("ul", { className: "fw-pagination__pages" }, pageList(page, count).map(function (p) {
      return h("li", { key: p }, typeof p === "string" ? h("span", { className: "fw-pagination__gap", "aria-hidden": true }, "…")
        : h("button", { type: "button", className: "fw-pagination__page", "aria-current": p === page ? "page" : undefined, "aria-label": "Page " + p, onClick: function () { st[1](p); } }, p));
    })),
    page < count ? h("button", { type: "button", className: "fw-pagination__step", onClick: function () { st[1](page + 1); } }, h("span", null, "Next"), h(Icon, { name: "chevron-right", size: 16 })) : null);
}

// NavBar: the app bar around shadcn/ui Navigation Menu (Radix Navigation Menu):
// plain links, or a link with `items` opens a panel of destinations.
function NavBar(props) {
  var NM = lib("RadixNavigationMenu");
  var open = React.useState(false);
  var links = props.links || [];
  function panelLink(it) {
    return h("li", { key: it.label },
      h(NM.Link, { asChild: true, active: !!it.active },
        h("a", { href: it.href, className: "fw-nav-bar__panel-link" },
          it.icon ? h(Icon, { name: it.icon, size: 20 }) : null,
          h("span", { className: "fw-nav-bar__panel-text" },
            h("span", { className: "fw-nav-bar__panel-title" }, it.label),
            it.description ? h("span", { className: "fw-nav-bar__panel-desc" }, it.description) : null))));
  }
  return h("header", { className: cx("fw-nav-bar", props.className) },
    h("div", { className: "fw-nav-bar__inner" },
      h("a", { href: props.homeHref || "#", className: "fw-nav-bar__brand" }, props.brand),
      h(NM.Root, { id: "fw-nav-main", "aria-label": "Main", className: cx("fw-nav-bar__nav", open[0] && "is-open"), defaultValue: props.defaultOpenItem, delayDuration: 150 },
        h(NM.List, { className: "fw-nav-bar__list" }, links.map(function (l) {
          if (l.items && l.items.length) {
            return h(NM.Item, { key: l.label, value: l.label },
              h(NM.Trigger, { className: cx("fw-nav-bar__link", "fw-nav-bar__trigger", l.active && "is-current") },
                l.label, h(Icon, { name: "chevron-down", size: 16, className: "fw-nav-bar__chevron" })),
              h(NM.Content, { className: "fw-nav-bar__content" }, h("ul", { className: "fw-nav-bar__panel" }, l.items.map(panelLink))));
          }
          return h(NM.Item, { key: l.label }, h(NM.Link, { href: l.href, active: !!l.active, className: "fw-nav-bar__link" }, l.label));
        })),
        h("div", { className: "fw-nav-bar__viewport-wrap" }, h(NM.Viewport, { className: "fw-nav-bar__viewport" }))),
      h("div", { className: "fw-nav-bar__actions" }, props.actions,
        h("span", { className: "fw-nav-bar__menu" }, h(NS.IconButton, { icon: "menu", label: open[0] ? "Close menu" : "Open menu", "aria-expanded": open[0], "aria-controls": "fw-nav-main", tooltip: false, onClick: function () { open[1](!open[0]); } })))));
}

function SideNav(props) {
  var closed = React.useState({});
  return h("nav", { "aria-label": props.label || "Sections", className: cx("fw-side-nav", props.className) },
    (props.sections || []).map(function (sec, si) {
      var isClosed = !!closed[0][si], listId = "fw-side-sec-" + si;
      return h("div", { key: si, className: "fw-side-nav__section" },
        sec.title ? (sec.collapsible
          ? h("button", { type: "button", className: "fw-side-nav__heading fw-side-nav__toggle", "aria-expanded": !isClosed, "aria-controls": listId,
              onClick: function () { var n = Object.assign({}, closed[0]); n[si] = !isClosed; closed[1](n); } }, sec.title, h(Icon, { name: isClosed ? "chevron-down" : "chevron-up", size: 16 }))
          : h("p", { className: "fw-side-nav__heading" }, sec.title)) : null,
        isClosed ? null : h("ul", { id: listId, className: "fw-side-nav__list" }, sec.items.map(function (it) {
          return h("li", { key: it.label }, h("a", { href: it.href || "#", className: "fw-side-nav__item", "aria-current": it.active ? "page" : undefined },
            it.icon ? h(Icon, { name: it.icon, size: 20 }) : null,
            h("span", { className: "fw-side-nav__label" }, it.label),
            it.badge != null ? h("span", { className: "fw-side-nav__badge" }, it.badge, h("span", { className: "fw-sr-only" }, it.badgeLabel ? " " + it.badgeLabel : "")) : null));
        })));
    }));
}

function Stepper(props) {
  var steps = props.steps || [], current = props.current || 0;
  return h("ol", { className: cx("fw-stepper", props.className), "aria-label": props.label || "Progress" }, steps.map(function (s, i) {
    var state = i < current ? "complete" : i === current ? "current" : "upcoming";
    return h("li", { key: i, className: "fw-stepper__step is-" + state, "aria-current": state === "current" ? "step" : undefined },
      h("span", { className: "fw-stepper__marker", "aria-hidden": true }, state === "complete" ? h(Icon, { name: "check", size: 16 }) : i + 1),
      h("span", { className: "fw-stepper__text" },
        h("span", { className: "fw-stepper__label" }, s.label),
        h("span", { className: "fw-stepper__status" }, state === "complete" ? "Done" : state === "current" ? "In progress" : s.description || "Not started")));
  }));
}

function Menu(props) {
  var autoId = React.useId(), id = "fw" + autoId.replace(/:/g, "");
  var open = React.useState(!!props.defaultOpen);
  var wrap = React.useRef(null), list = React.useRef(null), trig = React.useRef(null);
  var close = React.useCallback(function (refocus) { open[1](false); if (refocus !== false && trig.current) trig.current.focus(); }, []);
  useClickOutside(wrap, React.useCallback(function () { close(false); }, []), open[0]);
  React.useEffect(function () { if (open[0] && !props.defaultOpen && list.current) { var f = list.current.querySelector('[role="menuitem"]:not([disabled])'); if (f) f.focus(); } }, [open[0]]);
  function onKey(e) {
    var items = Array.prototype.slice.call(list.current.querySelectorAll('[role="menuitem"]:not([disabled])'));
    var i = items.indexOf(document.activeElement);
    if (e.key === "ArrowDown") { e.preventDefault(); items[(i + 1) % items.length].focus(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
    else if (e.key === "Home") { e.preventDefault(); items[0].focus(); }
    else if (e.key === "End") { e.preventDefault(); items[items.length - 1].focus(); }
    else if (e.key === "Escape" || e.key === "Tab") { close(e.key === "Escape"); }
  }
  var trigger = React.cloneElement(props.trigger, { ref: trig, "aria-haspopup": "menu", "aria-expanded": open[0], "aria-controls": id, onClick: function () { open[1](!open[0]); } });
  return h("div", { ref: wrap, className: cx("fw-menu", props.align === "end" && "fw-menu--end", props.className) }, trigger,
    open[0] ? h("div", { ref: list, id: id, role: "menu", className: "fw-menu__list", onKeyDown: onKey, "aria-label": props.label },
      (props.items || []).map(function (it, i) {
        if (it.separator) return h("div", { key: i, role: "separator", className: "fw-menu__sep" });
        return h("button", { key: i, type: "button", role: "menuitem", tabIndex: -1, disabled: it.disabled, className: cx("fw-menu__item", it.danger && "fw-menu__item--danger"),
          onClick: function () { if (it.onSelect) it.onSelect(); close(); } },
          it.icon ? h(Icon, { name: it.icon, size: 20 }) : null, h("span", { className: "fw-menu__label" }, it.label),
          it.shortcut ? h("kbd", { className: "fw-menu__kbd" }, it.shortcut) : null);
      })) : null);
}

NS.Tabs = Tabs; NS.Breadcrumbs = Breadcrumbs; NS.Pagination = Pagination; NS.NavBar = NavBar;
NS.SideNav = SideNav; NS.Stepper = Stepper; NS.Menu = Menu;
