export interface TabItem { value: string; label: React.ReactNode; icon?: string; count?: number; disabled?: boolean; content?: React.ReactNode }
export interface TabsProps {
  items: TabItem[];
  value?: string; defaultValue?: string; onChange?: (value: string) => void;
  /** `line` for page sections; `contained` for switching views inside a card. */
  variant?: 'line' | 'contained';
  /** Accessible name for the tab list. */
  label?: string;
}
export declare function Tabs(props: TabsProps): React.ReactElement;
export interface BreadcrumbsProps { items: Array<{ label: string; href?: string }>; /** Collapse the middle beyond this many. Default 4. */ maxItems?: number; label?: string }
export declare function Breadcrumbs(props: BreadcrumbsProps): React.ReactElement;
export interface PaginationProps { pageCount: number; page?: number; defaultPage?: number; onChange?: (page: number) => void; label?: string }
export declare function Pagination(props: PaginationProps): React.ReactElement;
export interface NavBarPanelItem { label: string; href: string; description?: string; icon?: string; active?: boolean }
export interface NavBarLink { label: string; href?: string; active?: boolean; items?: NavBarPanelItem[] }
export interface NavBarProps {
  /** The product name or logo element. */
  brand: React.ReactNode; homeHref?: string;
  /** Built on shadcn/ui Navigation Menu (Radix). A link with `items` opens a panel of destinations. */
  links?: Array<NavBarLink>;
  /** Label of a link with items whose panel starts open (previews, onboarding). */
  defaultOpenItem?: string;
  /** Right-side slot: buttons, avatar. */
  actions?: React.ReactNode;
}
export declare function NavBar(props: NavBarProps): React.ReactElement;
export interface SideNavItem { label: string; href?: string; icon?: string; active?: boolean; /** Count shown at the end. */ badge?: number | string; /** Screen-reader words after the badge: "unread votes". */ badgeLabel?: string }
export interface SideNavProps { sections: Array<{ title?: string; collapsible?: boolean; items: SideNavItem[] }>; label?: string }
export declare function SideNav(props: SideNavProps): React.ReactElement;
export interface StepperProps { steps: Array<{ label: string; description?: string }>; /** Index of the current step; earlier ones are complete. */ current: number; label?: string }
export declare function Stepper(props: StepperProps): React.ReactElement;
export interface MenuItem { label?: string; icon?: string; shortcut?: string; danger?: boolean; disabled?: boolean; separator?: boolean; onSelect?: () => void }
export interface MenuProps {
  /** A Button or IconButton element; the menu wires aria-expanded and onClick. */
  trigger: React.ReactElement;
  items: MenuItem[];
  align?: 'start' | 'end';
  label?: string;
  defaultOpen?: boolean;
}
export declare function Menu(props: MenuProps): React.ReactElement;
