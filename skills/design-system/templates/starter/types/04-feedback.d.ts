export type Tone = 'neutral' | 'info' | 'success' | 'warning' | 'danger';
export interface AlertProps {
  tone?: Exclude<Tone, 'neutral'>;
  title?: React.ReactNode; children?: React.ReactNode;
  /** A Button or Link for the next step. */
  action?: React.ReactNode;
  /** Adds a close button. Don't make critical alerts dismissible. */
  onDismiss?: () => void; dismissLabel?: string;
  /** role="alert" (interrupts screen readers): only for urgent problems. Default role="status". */
  urgent?: boolean;
  icon?: string;
}
export declare function Alert(props: AlertProps): React.ReactElement;
export interface ToastProps {
  tone?: Tone; children: React.ReactNode;
  /** Text for one action, usually "Undo". A toast with an action never auto-dismisses. */
  action?: string; onAction?: () => void;
  onClose?: () => void;
  /** Auto-dismiss after ms (paused on hover and focus). Default none. */
  duration?: number;
}
export declare function Toast(props: ToastProps): React.ReactElement;
export interface ProgressBarProps {
  label: string;
  /** Omit for indeterminate. */
  value?: number; max?: number;
  /** Replaces the percentage: "3 of 6 voted". */
  valueText?: string;
  hideLabel?: boolean; showValue?: boolean;
  size?: 'sm' | 'md'; tone?: 'success' | 'danger';
}
export declare function ProgressBar(props: ProgressBarProps): React.ReactElement;
export interface SpinnerProps { size?: 'sm' | 'md' | 'lg'; /** Screen-reader text. Default "Loading". */ label?: string; /** Inside a labelled control (Button loading). */ decorative?: boolean }
export declare function Spinner(props: SpinnerProps): React.ReactElement;
export interface SkeletonProps { variant?: 'text' | 'block' | 'circle'; lines?: number; width?: string | number; height?: string | number }
export declare function Skeleton(props: SkeletonProps): React.ReactElement;
export interface EmptyStateProps { icon?: string; title: React.ReactNode; children?: React.ReactNode; /** The action that fills this space. */ action?: React.ReactNode }
export declare function EmptyState(props: EmptyStateProps): React.ReactElement;
