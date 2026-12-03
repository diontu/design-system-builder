interface FieldProps {
  /** Visible label (required; never use placeholder as the label). */
  label: React.ReactNode;
  /** Helper sentence under the control. */
  hint?: React.ReactNode;
  /** Error message: sets aria-invalid, red border, alert icon. Say how to fix it. */
  error?: string;
  required?: boolean;
}
export interface TextFieldProps extends FieldProps, Omit<React.InputHTMLAttributes<HTMLInputElement>, 'size' | 'prefix'> {
  type?: 'text' | 'email' | 'password' | 'number' | 'search' | 'tel' | 'url';
  /** Leading icon name. */
  iconStart?: string;
  /** Short text inside the box before / after the value ("$", "nights"). */
  prefix?: string; suffix?: string;
  size?: 'md' | 'lg';
}
export declare function TextField(props: TextFieldProps): React.ReactElement;
export interface TextAreaProps extends FieldProps, React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  /** Shows a live "n / max" counter. */
  maxLength?: number;
}
export declare function TextArea(props: TextAreaProps): React.ReactElement;
export interface SelectOption { value: string; label: string; description?: string; disabled?: boolean }
export interface SelectProps extends FieldProps {
  options: Array<SelectOption | string>;
  value?: string | null; defaultValue?: string | null; onChange?: (value: string) => void;
  /** Shown in the trigger until a choice is made. */
  placeholder?: string;
  /** Adds a hidden input so the value submits with a form. */
  name?: string;
  disabled?: boolean; id?: string;
  /** Preview/testing: start open. */
  defaultOpen?: boolean;
}
export declare function Select(props: SelectProps): React.ReactElement;
export interface ComboboxOption { value: string; label: string; description?: string }
export interface ComboboxProps extends FieldProps {
  options: Array<ComboboxOption | string>;
  value?: string | null; defaultValue?: string | null; onChange?: (value: string) => void;
  placeholder?: string; disabled?: boolean;
  /** Text shown when nothing matches. */
  emptyText?: string;
  /** Preview/testing: start open, with this query typed. */
  defaultOpen?: boolean; defaultQuery?: string;
}
export declare function Combobox(props: ComboboxProps): React.ReactElement;
export interface CheckboxProps extends Omit<React.InputHTMLAttributes<HTMLInputElement>, 'type'> {
  label: React.ReactNode;
  description?: React.ReactNode;
  error?: string;
  /** "Some selected" state for a parent checkbox. */
  indeterminate?: boolean;
}
export declare function Checkbox(props: CheckboxProps): React.ReactElement;
export interface RadioProps extends Omit<React.InputHTMLAttributes<HTMLInputElement>, 'type'> { label: React.ReactNode; description?: React.ReactNode }
export declare function Radio(props: RadioProps): React.ReactElement;
export interface RadioGroupProps extends FieldProps {
  options: Array<{ value: string; label: string; description?: string; disabled?: boolean } | string>;
  value?: string; defaultValue?: string; onChange?: (value: string) => void;
  orientation?: 'vertical' | 'horizontal';
  name?: string; disabled?: boolean;
}
export declare function RadioGroup(props: RadioGroupProps): React.ReactElement;
export interface SwitchProps {
  label: React.ReactNode; description?: React.ReactNode;
  checked?: boolean; defaultChecked?: boolean; onChange?: (checked: boolean) => void;
  disabled?: boolean; id?: string;
}
export declare function Switch(props: SwitchProps): React.ReactElement;
export interface SliderProps {
  label: React.ReactNode;
  min?: number; max?: number; step?: number;
  value?: number; defaultValue?: number; onChange?: (value: number) => void;
  /** Formats the visible value and aria-valuetext ("$120 per night"). */
  formatValue?: (value: number) => string;
  /** Values shown as labels under the track. */
  marks?: number[];
  disabled?: boolean;
}
export declare function Slider(props: SliderProps): React.ReactElement;
export interface DatePickerProps extends FieldProps {
  /** ISO date "YYYY-MM-DD". */
  value?: string | null; defaultValue?: string | null; onChange?: (value: string) => void;
  min?: string; max?: string;
  /** BCP 47 locale for month and weekday names. Default "en-US". */
  locale?: string;
  placeholder?: string; disabled?: boolean;
  /** Preview/testing: start open; pin "today". */
  defaultOpen?: boolean; today?: string;
}
export declare function DatePicker(props: DatePickerProps): React.ReactElement;
export interface UploadedFile { name: string; size: number; /** 0–100 while uploading. */ progress?: number; error?: string }
export interface FileUploadProps {
  label: React.ReactNode;
  /** Accepted types and size limit, in words: "JPG or PNG, up to 10 MB". */
  hint?: string;
  accept?: string; multiple?: boolean; disabled?: boolean; error?: string;
  /** The files to list; the app owns upload state. */
  files?: UploadedFile[];
  onFiles?: (files: File[]) => void;
  onRemove?: (file: UploadedFile) => void;
  prompt?: string;
}
export declare function FileUpload(props: FileUploadProps): React.ReactElement;
