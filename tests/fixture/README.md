Fernway is a trip planner for small groups of friends: one shared itinerary, the places everyone saved, and who paid for what. It is calm, precise and warm. This is the test fixture the plugin's CI builds; it isn't a real brand.

## Agent rules

**Always**
- Use semantic tokens, never raw steps or hex values.
- Build with what Fernway is built with: NavBar, Tooltip and Drawer are shadcn/ui; Table is TanStack Table v8.

**Never**
- Decorative gradients, glassmorphism, neon glows, colored left-border cards.

**Brand don'ts**
- AP-BRAND-01: Don't use bouncy motion.

**Intentional exceptions**
- None.

## Color

Mostly neutral surfaces with `primary` for the one main action.

## Components

Load React 18, the libraries in `components/lib/`, then the bundle; components are on `window.Fernway`.
