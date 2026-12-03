export interface CardProps {
  title?: React.ReactNode; eyebrow?: React.ReactNode; children?: React.ReactNode; footer?: React.ReactNode;
  /** An <img> or illustration, shown 16:9 on top. */
  media?: React.ReactNode;
  variant?: 'outlined' | 'elevated';
  /** Makes the whole card one link (href) or button (onClick), via the title. */
  href?: string; onClick?: () => void;
  titleAs?: 'h2' | 'h3' | 'h4';
}
export declare function Card(props: CardProps): React.ReactElement;
export interface TableColumn<Row = any> {
  key: string; header: React.ReactNode; align?: 'start' | 'end'; sortable?: boolean; width?: string;
  render?: (row: Row) => React.ReactNode;
  /** Value to sort by when the shown text doesn't sort right ("2 h" vs "15 min"): return minutes, a timestamp… */
  sortValue?: (row: Row) => number | string;
}
export interface TableProps<Row = any> {
  columns: TableColumn<Row>[]; rows: Row[];
  /** Field holding a unique id. Default "id". */
  rowKey?: string;
  caption?: React.ReactNode;
  /** Sorting runs in TanStack Table. Controlled with sortKey/sortDir/onSort, or start from defaultSortKey/defaultSortDir. */
  sortKey?: string; sortDir?: 'asc' | 'desc'; onSort?: (key: string, dir: 'asc' | 'desc') => void;
  defaultSortKey?: string; defaultSortDir?: 'asc' | 'desc';
  /** true: rows arrive sorted (server-side); the table only shows the sort state. */
  manualSorting?: boolean;
  /** Selection runs in TanStack Table; controlled with selected/onSelectChange, or left to the table. */
  selectable?: boolean; selected?: Array<string | number>; onSelectChange?: (ids: Array<string | number>) => void;
  /** What shows when rows is empty: say what goes here. */
  empty?: React.ReactNode;
  density?: 'comfortable' | 'compact';
}
/** Built on the shadcn/ui Data Table pattern: TanStack Table v8 state with this system's table markup. */
export declare function Table(props: TableProps): React.ReactElement;
export interface BadgeProps { tone?: 'neutral' | 'primary' | 'accent' | 'success' | 'warning' | 'danger' | 'info'; dot?: boolean; icon?: string; children: React.ReactNode }
export declare function Badge(props: BadgeProps): React.ReactElement;
export interface TagProps {
  children: React.ReactNode; icon?: string;
  /** Removable tag: adds an x button labelled "Remove <children>". */
  onRemove?: () => void; removeLabel?: string;
  /** Selectable (filter chip): renders a toggle button with aria-pressed. */
  selected?: boolean; onClick?: () => void;
  disabled?: boolean;
}
export declare function Tag(props: TagProps): React.ReactElement;
export interface AvatarProps { name: string; src?: string; size?: 'xs' | 'sm' | 'md' | 'lg'; /** Announced with the name. */ status?: 'online' | 'away' }
export declare function Avatar(props: AvatarProps): React.ReactElement;
export interface AvatarGroupProps { people: Array<{ name: string; src?: string }>; max?: number; size?: 'xs' | 'sm' | 'md'; label?: string }
export declare function AvatarGroup(props: AvatarGroupProps): React.ReactElement;
export interface AccordionProps {
  items: Array<{ value: string; title: React.ReactNode; content: React.ReactNode; disabled?: boolean }>;
  /** Like shadcn/ui: `single` (default) opens one at a time; `multiple` lets several stay open. */
  type?: 'single' | 'multiple';
  /** Single mode: allow closing the open item. Default true. */
  collapsible?: boolean;
  /** Open item(s): a value for single, an array for multiple. */
  value?: string | string[]; defaultValue?: string | string[];
  onValueChange?: (value: string | string[]) => void;
  headingAs?: 'h2' | 'h3' | 'h4';
}
export declare function Accordion(props: AccordionProps): React.ReactElement;
export interface DividerProps { orientation?: 'horizontal' | 'vertical'; label?: React.ReactNode }
export declare function Divider(props: DividerProps): React.ReactElement;
export interface IconProps { name: string; size?: number; /** Only when the icon alone carries meaning. */ label?: string; className?: string }
export declare function Icon(props: IconProps): React.ReactElement | null;
