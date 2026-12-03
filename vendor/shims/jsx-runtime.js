var React = window.React;
function jsx(type, props, key) {
  var p = {};
  for (var k in props) if (k !== "children") p[k] = props[k];
  if (key !== undefined) p.key = key;
  var c = props && props.children;
  return c === undefined ? React.createElement(type, p) : Array.isArray(c) ? React.createElement.apply(null, [type, p].concat(c)) : React.createElement(type, p, c);
}
module.exports = { jsx: jsx, jsxs: jsx, jsxDEV: jsx, Fragment: React.Fragment };
