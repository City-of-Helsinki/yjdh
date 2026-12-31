import {
  NumberInput as HdsNumberInput,
  TextArea as HdsTextArea,
  TextInput as HdsTextInput,
} from 'hds-react';
import InputProps from 'kesaseteli-shared/types/input-props';
import React from 'react';
import { FieldValues, useFormContext } from 'react-hook-form';
import {
  $GridCell,
  GridCellProps,
} from 'shared/components/forms/section/FormSection.sc';

import { $TextInput } from './TextInput.sc';

export type TextInputProps<T extends FieldValues> = InputProps<T> & {
  type?: 'text' | 'decimal' | 'number' | 'textArea';
  placeholder?: string;
  onBlur?: React.FocusEventHandler<HTMLInputElement | HTMLTextAreaElement>;
  inputRef?: React.RefCallback<HTMLInputElement | HTMLTextAreaElement>;
} & GridCellProps;

const getComponentType = <T extends FieldValues>(
  type: TextInputProps<T>['type']
): typeof HdsTextInput | typeof HdsNumberInput | typeof HdsTextArea => {
  switch (type) {
    case 'number':
    case 'decimal':
      return HdsNumberInput;

    case 'textArea':
      return HdsTextArea;

    case 'text':
    default:
      return HdsTextInput;
  }
};

const TextInput = <T extends FieldValues>({
  id,
  type = 'text',
  placeholder,
  initialValue,
  label = '',
  errorText,
  registerOptions = {},
  onChange,
  onBlur,
  inputRef,
  autoComplete,
  inputMode,
  disabled,
  readOnly,
  helperText,
  ...rest
}: TextInputProps<T>): React.ReactElement<T> => {
  const { $colSpan, $rowSpan, $colStart, alignSelf, justifySelf } = rest;
  const $gridCellProps = {
    $colSpan,
    $rowSpan,
    $colStart,
    alignSelf,
    justifySelf,
  };
  const { register, watch } = useFormContext<T>();
  const value = watch(id) as string;
  const preventScrolling = React.useCallback(
    (event: React.WheelEvent<HTMLInputElement>) => event.currentTarget.blur(),
    []
  );

  const lengthIndicator = React.useMemo(
    () =>
      type === 'textArea' && registerOptions.maxLength && value?.length > 0
        ? `${value?.length}/${registerOptions.maxLength as number}`
        : undefined,
    [registerOptions.maxLength, type, value?.length]
  );

  const registerEvents = { ...register(id, registerOptions) };

  const mergedRef = React.useCallback(
    (node: HTMLInputElement | HTMLTextAreaElement | null) => {
      const registerRef = registerEvents.ref as
        | React.RefCallback<HTMLInputElement | HTMLTextAreaElement>
        | React.MutableRefObject<HTMLInputElement | HTMLTextAreaElement | null>
        | undefined;

      if (typeof registerRef === 'function') {
        registerRef(node);
      }

      if (typeof inputRef === 'function') {
        inputRef(node);
      }
    },
    [registerEvents.ref, inputRef]
  );

  return (
    <$GridCell {...$gridCellProps}>
      <$TextInput
        {...registerEvents}
        ref={mergedRef}
        onChange={(
          e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
        ) => {
          void registerEvents.onChange(e);
          if (onChange) {
            onChange(e.target.value);
          }
        }}
        onBlur={(
          e: React.FocusEvent<HTMLInputElement | HTMLTextAreaElement>
        ) => {
          void registerEvents.onBlur(e);
          if (onBlur) {
            onBlur(e);
          }
        }}
        as={getComponentType(type) as React.ElementType}
        key={id}
        id={id}
        data-testid={id}
        name={id}
        placeholder={placeholder}
        required={Boolean(registerOptions.required)}
        max={(registerOptions.maxLength as number) ?? undefined}
        helperText={helperText ?? lengthIndicator}
        defaultValue={initialValue}
        onWheel={preventScrolling}
        errorText={errorText}
        label={label}
        invalid={Boolean(errorText)}
        aria-invalid={Boolean(errorText)}
        autoComplete={autoComplete}
        inputMode={inputMode}
        disabled={disabled}
        readOnly={readOnly}
      />
    </$GridCell>
  );
};

export default TextInput;
