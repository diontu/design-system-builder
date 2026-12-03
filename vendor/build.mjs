// Bundles each library the starter components are built on into ONE classic script
// that defines a global (window.RadixTooltip …) and reads React from window.React.
// Output: ../skills/design-system/templates/lib/<file>.js and libraries.json.
// Every bundle starts with the license notices of every package inside it.
//
//   cd vendor && npm ci && npm run build
import * as esbuild from "esbuild";
import fs from "fs";
import path from "path";

const OUT = path.resolve("../skills/design-system/templates/lib");
const LIBS = [
  // [npm package, global, output file, what it exports]
  ["@radix-ui/react-navigation-menu", "RadixNavigationMenu", "radix-navigation-menu.js", 'export * from "@radix-ui/react-navigation-menu";'],
  ["@radix-ui/react-tooltip", "RadixTooltip", "radix-tooltip.js", 'export * from "@radix-ui/react-tooltip";'],
  ["vaul", "Vaul", "vaul.js", 'export { Drawer } from "vaul";'],
  ["@tanstack/react-table", "TanStackTable", "tanstack-react-table.js", 'export * from "@tanstack/react-table";'],
];

// react, react-dom and the JSX runtime come from the page (React 18 UMD globals)
const reactGlobals = {
  name: "react-globals",
  setup(b) {
    b.onResolve({ filter: /^react$/ }, () => ({ path: path.resolve("shims/react.js") }));
    b.onResolve({ filter: /^react-dom(\/client)?$/ }, () => ({ path: path.resolve("shims/react-dom.js") }));
    b.onResolve({ filter: /^react\/jsx(-dev)?-runtime$/ }, () => ({ path: path.resolve("shims/jsx-runtime.js") }));
  },
};

const MIT_BODY = `Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.`;

function pkgOf(input) {
  const m = input.match(/node_modules\/((?:@[^/]+\/)?[^/]+)/);
  return m && m[1];
}

function licenseText(pkg) {
  const dir = path.resolve("node_modules", pkg);
  const meta = JSON.parse(fs.readFileSync(path.join(dir, "package.json"), "utf8"));
  const file = fs.readdirSync(dir).find((f) => /^(licen[cs]e|copying)(\.(md|txt))?$/i.test(f));
  let text;
  if (file) text = fs.readFileSync(path.join(dir, file), "utf8").trim();
  else if (meta.license === "MIT") {
    // some packages declare MIT without shipping the file: carry the standard MIT text with their author
    const author = typeof meta.author === "string" ? meta.author : meta.author ? meta.author.name : meta.name + " contributors";
    text = `MIT License\n\nCopyright (c) ${author}\n\n` + MIT_BODY;
  } else throw new Error(`${pkg}: no license file and not MIT; check its terms before bundling it`);
  return { name: pkg, version: meta.version, license: meta.license, text };
}

fs.mkdirSync(OUT, { recursive: true });
const manifest = [];
for (const [pkg, global, file, entry] of LIBS) {
  const result = await esbuild.build({
    stdin: { contents: entry, resolveDir: process.cwd(), loader: "js" },
    bundle: true, format: "iife", globalName: global, minify: true, target: "es2019",
    write: false, metafile: true, plugins: [reactGlobals], legalComments: "none", charset: "utf8",
    define: { "process.env.NODE_ENV": '"production"' },
  });
  const pkgs = [...new Set(Object.keys(result.metafile.inputs).map(pkgOf).filter(Boolean))].sort();
  const notices = pkgs.map(licenseText);
  const banner = "/*!\n * " + `${pkg} ${notices.find((n) => n.name === pkg).version} as window.${global}, bundled for design-system-builder.\n` +
    " * Contains these packages, each under its own license below:\n" +
    notices.map((n) => ` *   ${n.name} ${n.version} (${n.license})`).join("\n") + "\n *\n" +
    notices.map((n) => ` * ---- ${n.name} ----\n` + n.text.replace(/\*\//g, "* /").split("\n").map((l) => " * " + l).join("\n")).join("\n *\n") +
    "\n */\n";
  let code = banner + result.outputFiles[0].text;
  // these scripts are inlined into pages by some consumers: never end a <script> early
  code = code.replace(/<\/script/gi, "<\\/script").replace(/<!--/g, "\\x3C!--");
  fs.writeFileSync(path.join(OUT, file), code);
  const version = notices.find((n) => n.name === pkg).version;
  manifest.push({ name: pkg, version, global, file: `components/lib/${file}`, license: notices.find((n) => n.name === pkg).license, contains: pkgs });
  console.log(`${file}: ${(code.length / 1024).toFixed(0)} KB, ${pkgs.length} packages`);
}
fs.writeFileSync(path.join(OUT, "libraries.json"), JSON.stringify(manifest, null, 1) + "\n");
console.log("wrote", path.join(OUT, "libraries.json"));
