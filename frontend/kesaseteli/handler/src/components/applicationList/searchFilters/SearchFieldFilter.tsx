import { Button, ButtonVariant, DateInput, TextInput } from 'hds-react';
import { useTranslation } from 'next-i18next';
import React, {
  forwardRef,
  useEffect,
  useImperativeHandle,
  useRef,
  useState,
} from 'react';
import useLocale from 'shared/hooks/useLocale';
import styled, { DefaultTheme } from 'styled-components';

const FILTER_WIDTH = '454px';

const $Wrapper = styled.div<{ $showDateInputs?: boolean }>`
  margin-bottom: 1rem;
  display: flex;
  align-items: flex-end;
  gap: ${(props: { theme: DefaultTheme }) => props.theme.spacing.s};
  ${(props) => (props.$showDateInputs ? '' : `width: ${FILTER_WIDTH};`)}
  flex-wrap: wrap;
`;

const $TextInput = styled(TextInput)`
  flex: 1;
  min-width: 200px;
`;

const $DateInput = styled(DateInput)`
  min-width: 150px;
`;

type SearchFieldFilterProps = {
  id: string;
  onSearch: (search: string, startDate?: string, endDate?: string) => void;
  search?: string;
  value?: string;
  label?: string;
  placeholder?: string;
  buttonText?: string;
  resetButtonText?: string;
  showDateInputs?: boolean;
  startDate?: string;
  endDate?: string;
  startDateLabel?: string;
  endDateLabel?: string;
};

type SearchInputHandle = {
  getValue: () => string;
  reset: () => void;
};

type SearchInputProps = {
  id: string;
  search?: string;
  value?: string;
  label?: string;
  placeholder?: string;
  onSearch: () => void;
};

const SearchInput = forwardRef<SearchInputHandle, SearchInputProps>(
  (
    { id, search, value: propValue, label, placeholder, onSearch },
    ref
  ): React.JSX.Element => {
    const { t } = useTranslation();
    const [value, setValue] = useState(propValue ?? search ?? '');

    useEffect(() => {
      if (propValue !== undefined || search !== undefined) {
        setValue(propValue ?? search ?? '');
      }
    }, [propValue, search]);

    useImperativeHandle(
      ref,
      () => ({
        getValue: () => value,
        reset: () => setValue(''),
      }),
      [value]
    );

    const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>): void => {
      if (e.key === 'Enter') {
        e.preventDefault();
        onSearch();
      }
    };

    return (
      <$TextInput
        id={id}
        label={label ?? t('common:applicationList.filterSearch', 'Haku')}
        placeholder={
          placeholder ??
          t('common:applicationList.filterSearchPlaceholder', 'Hae hakemuksia')
        }
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
      />
    );
  }
);

type DateInputsHandle = {
  getValues: () => { startDate: string; endDate: string };
  reset: () => void;
};

type DateInputsProps = {
  id: string;
  startDate?: string;
  endDate?: string;
  startDateLabel?: string;
  endDateLabel?: string;
};

const DateInputs = forwardRef<DateInputsHandle, DateInputsProps>(
  (
    {
      id,
      startDate: propStartDate,
      endDate: propEndDate,
      startDateLabel,
      endDateLabel,
    },
    ref
  ): React.JSX.Element => {
    const { t } = useTranslation();
    const locale = useLocale();
    const [startDate, setStartDate] = useState(propStartDate ?? '');
    const [endDate, setEndDate] = useState(propEndDate ?? '');

    useEffect(() => {
      if (propStartDate !== undefined) {
        setStartDate(propStartDate);
      }
    }, [propStartDate]);

    useEffect(() => {
      if (propEndDate !== undefined) {
        setEndDate(propEndDate);
      }
    }, [propEndDate]);

    useImperativeHandle(
      ref,
      () => ({
        getValues: () => ({ startDate, endDate }),
        reset: () => {
          setStartDate('');
          setEndDate('');
        },
      }),
      [endDate, startDate]
    );

    return (
      <>
        <$DateInput
          id={`${id}-start-date`}
          label={
            startDateLabel ??
            t('common:applicationList.filterStartDate', 'Alkupäivä')
          }
          value={startDate}
          onChange={setStartDate}
          language={locale}
        />
        <$DateInput
          id={`${id}-end-date`}
          label={
            endDateLabel ??
            t('common:applicationList.filterEndDate', 'Loppupäivä')
          }
          value={endDate}
          onChange={setEndDate}
          language={locale}
        />
      </>
    );
  }
);

export default function SearchFieldFilter({
  id,
  onSearch,
  search,
  value: propValue,
  label,
  placeholder,
  buttonText,
  resetButtonText,
  showDateInputs = false,
  startDate: propStartDate,
  endDate: propEndDate,
  startDateLabel,
  endDateLabel,
}: Readonly<SearchFieldFilterProps>): React.JSX.Element {
  const { t } = useTranslation();
  const searchInputRef = useRef<SearchInputHandle>(null);
  const dateInputsRef = useRef<DateInputsHandle>(null);

  const handleSearch = (): void => {
    const searchValue = searchInputRef.current?.getValue() ?? '';

    if (showDateInputs) {
      const { startDate, endDate } = dateInputsRef.current?.getValues() ?? {
        startDate: '',
        endDate: '',
      };
      onSearch(searchValue, startDate, endDate);
    } else {
      onSearch(searchValue);
    }
  };

  const handleReset = (): void => {
    searchInputRef.current?.reset();
    dateInputsRef.current?.reset();

    if (showDateInputs) {
      onSearch('', '', '');
    } else {
      onSearch('');
    }
  };

  return (
    <$Wrapper $showDateInputs={showDateInputs}>
      {showDateInputs && (
        <DateInputs
          ref={dateInputsRef}
          id={id}
          startDate={propStartDate}
          endDate={propEndDate}
          startDateLabel={startDateLabel}
          endDateLabel={endDateLabel}
        />
      )}
      <SearchInput
        ref={searchInputRef}
        id={id}
        search={search}
        value={propValue}
        label={label}
        placeholder={placeholder}
        onSearch={handleSearch}
      />
      <Button id={`${id}-search-button`} onClick={handleSearch} type="button">
        {buttonText ?? t('common:applicationList.searchButton', 'Hae')}
      </Button>
      <Button
        id={`${id}-reset-button`}
        variant={ButtonVariant.Secondary}
        onClick={handleReset}
        type="button"
      >
        {resetButtonText ?? t('common:applicationList.resetButton', 'Tyhjennä')}
      </Button>
    </$Wrapper>
  );
}
