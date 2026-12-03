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
/** Built on shadcn/ui Drawer (vaul). 'right' for forms on desktop, 'bottom' on phones. */
export interface DrawerProps extends Omit<DialogProps, 'size' | 'alert'> { side?: 'right' | 'left' | 'bottom' }
export declare function Drawer(props: DrawerProps): React.ReactElement | null;
export interface TooltipProps {
  /** Short supplementary text: never the only copy of important information. */
  content: React.ReactNode;
  /** One focusable element. */
  children: React.ReactElement;
  /** Preferred side; Radix flips it when there is no room. */
  placement?: 'top' | 'bottom' | 'left' | 'right';
  defaultOpen?: boolean;
  open?: boolean; onOpenChange?: (open: boolean) => void;
  /** Hover delay in ms. Default 300. */
  delay?: number;
}
/** Built on shadcn/ui Tooltip (Radix Tooltip). */
export declare function Tooltip(props: TooltipProps): React.ReactElement;
export interface PopoverProps { trigger: React.ReactElement; title?: React.ReactNode; children: React.ReactNode; label?: string; placement?: 'bottom' | 'top'; defaultOpen?: boolean }
export declare function Popover(props: PopoverProps): React.ReactElement;
