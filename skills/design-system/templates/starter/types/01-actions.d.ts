export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  /** Visual weight. One `primary` per view; `danger` for destructive actions. Default `secondary`. */
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  /** Height from size-control-sm/md/lg. Default `md`. */
  size?: 'sm' | 'md' | 'lg';
  /** Shows a spinner, keeps the width, sets aria-busy and disables the button. */
  loading?: boolean;
  /** Icon name from the Icon set, before / after the label. */
  iconStart?: string;
  iconEnd?: string;
  /** Stretch to the container width (phones). */
  fullWidth?: boolean;
}
export declare function Button(props: ButtonProps): React.ReactElement;

export interface IconButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  /** Icon name from the Icon set. */
  icon: string;
  /** Required accessible name; also shown as the tooltip. */
  label: string;
  /** Default `ghost`. */
  variant?: 'ghost' | 'secondary' | 'primary';
  size?: 'sm' | 'md' | 'lg';
  /** Set false to skip the tooltip (when a visible label sits next to it). */
  tooltip?: boolean;
}
export declare function IconButton(props: IconButtonProps): React.ReactElement;

export interface LinkProps extends React.AnchorHTMLAttributes<HTMLAnchorElement> {
  /** Opens in a new tab; adds the external-link icon and screen-reader text. */
  external?: boolean;
  /** A standalone link (not inside a sentence): bold, no underline until hover, trailing arrow. */
  standalone?: boolean;
}
export declare function Link(props: LinkProps): React.ReactElement;
