export interface DialogProps {
  open: boolean; onClose: () => void;
  title: React.ReactNode; description?: React.ReactNode; children?: React.ReactNode;
  /** Buttons, right-aligned: secondary first, primary last. */
  footer?: React.ReactNode;
  size?: 'sm' | 'md' | 'lg';
  /** role="alertdialog" for destructive confirmations. */
  alert?: boolean;
  /** false: no close button, Escape and scrim still blocked only by your onClose. */
  dismissible?: boolean;
}
export declare function Dialog(props: DialogProps): React.ReactElement | null;
export interface DrawerProps extends Omit<DialogProps, 'size' | 'alert'> { side?: 'right' | 'left' }
export declare function Drawer(props: DrawerProps): React.ReactElement | null;
export interface TooltipProps {
  /** Short supplementary text: never the only copy of important information. */
  content: React.ReactNode;
  /** One focusable element. */
  children: React.ReactElement;
  placement?: 'top' | 'bottom' | 'left' | 'right';
  defaultOpen?: boolean;
}
export declare function Tooltip(props: TooltipProps): React.ReactElement;
export interface PopoverProps { trigger: React.ReactElement; title?: React.ReactNode; children: React.ReactNode; label?: string; placement?: 'bottom' | 'top'; defaultOpen?: boolean }
export declare function Popover(props: PopoverProps): React.ReactElement;
