import { Notification as HdsNotification, Search } from 'hds-react';
import CompanyInfoGrid from 'kesaseteli/employer/components/application/companyInfo/CompanyInfo';
import IbanInput from 'kesaseteli/employer/components/application/form/IbanInput';
import TextInput from 'kesaseteli/employer/components/application/form/TextInput';
import EmployerErrorSummary from 'kesaseteli/employer/components/application/steps/step1/EmployerErrorSummary';
import useIsForeignIban from 'kesaseteli/employer/hooks/application/useIsForeignIban';
import useOfficesQuery, {
  Office,
} from 'kesaseteli/employer/hooks/backend/useOfficesQuery';
import ApplicationFormData from 'kesaseteli-shared/types/application-form-data';
import { Trans, useTranslation } from 'next-i18next';
import React from 'react';
import { useFormContext } from 'react-hook-form';
import FormSection from 'shared/components/forms/section/FormSection';
import { $GridCell } from 'shared/components/forms/section/FormSection.sc';
import LinkText from 'shared/components/link-text/LinkText';
import { EMAIL_REGEX } from 'shared/constants';

import { $Instructions } from './Step1EmployerAndEmployment.sc';

const EmployerForm: React.FC = () => {
  const { t } = useTranslation();
  const { setValue, unregister, watch, getValues } =
    useFormContext<ApplicationFormData>();
  const isForeignIban = useIsForeignIban();
  const { data: offices = [] } = useOfficesQuery();

  const officesRef = React.useRef(offices);

  React.useEffect(() => {
    officesRef.current = offices;
  }, [offices]);

  const officeValue = watch('office') || '';
  const [officeInputValue, setOfficeInputValue] = React.useState(officeValue);
  const hasInteractedWithOfficeRef = React.useRef(false);

  React.useEffect(() => {
    setOfficeInputValue(officeValue);
  }, [officeValue]);

  const searchTexts = React.useMemo(
    () => ({
      label: t('common:application.form.inputs.office'),
      placeholder:
        t('common:application.form.placeholders.office', {
          defaultValue: '',
        }) || undefined,
      searchPlaceholder:
        t('common:application.form.placeholders.office', {
          defaultValue: '',
        }) || undefined,
      searching: t('common:application.loading'),
    }),
    [t]
  );

  const onSearchOffices = React.useCallback(async (searchValue: string) => {
    const getOfficeName = (office: Office): string =>
      typeof office === 'string' ? office : office?.name ?? '';

    const normalizedSearchValue = searchValue.toLowerCase();

    const filtered = officesRef.current.filter((office) =>
      getOfficeName(office).toLowerCase().includes(normalizedSearchValue)
    );

    return {
      options: filtered.map((office) => {
        const name = getOfficeName(office);
        return {
          label: name,
          value: name,
        };
      }),
    };
  }, []);

  const setOfficeValue = React.useCallback(
    (value: string) => {
      const currentOffice = getValues('office') || '';
      if (value === currentOffice) {
        return;
      }
      setOfficeInputValue(value);
      setValue('office', value, {
        shouldDirty: true,
        shouldTouch: true,
        shouldValidate: true,
      });
    },
    [getValues, setValue]
  );

  /*
    normalizOfficeValue makes the return value of Search component safely a string.
    Search component may return either a raw string, an option object with a label,
    or an option object with both label and value. Or then, something unexpected.
    1. If value is already a string, return it
    2. If value is an object with a value property, return the value property
    3. If value is an object with a label property, return the label property
    4. Otherwise, return an empty string
    */
  const normalizeOfficeValue = React.useCallback((value: unknown): string => {
    if (typeof value === 'string') {
      return value;
    }

    if (
      value &&
      typeof value === 'object' &&
      'value' in value &&
      typeof value.value === 'string'
    ) {
      return value.value;
    }

    if (
      value &&
      typeof value === 'object' &&
      'label' in value &&
      typeof value.label === 'string'
    ) {
      return value.label;
    }

    return '';
  }, []);

  const saveCurrentOfficeInputValue = React.useCallback(() => {
    window.requestAnimationFrame(() => {
      const input = document.querySelector<HTMLInputElement>('#office');
      if (input) {
        setOfficeValue(input.value);
      }
    });
  }, [setOfficeValue]);

  /*
  In case the foreignIbanFields are not empty, we need to clear them when the isForeignIban changes.
  Rationale: for example, if the user:
  1. Enters foreign IBAN
  2. Fills in payee and bank details
  3. Changes the IBAN to a Finnish IBAN
  This effect clears the foreign-bank fields so stale values are not accidentally submitted.
   */
  const foreignIbanFields = React.useMemo(
    () =>
      [
        'payee_name',
        'payee_address',
        'bank_swift_bic_code',
        'bank_name',
        'bank_address',
      ] satisfies Array<keyof ApplicationFormData>,
    []
  );

  React.useEffect(() => {
    if (!isForeignIban) {
      foreignIbanFields.forEach((field) => {
        setValue(field, '');
        unregister(field);
      });
    }
  }, [foreignIbanFields, isForeignIban, setValue, unregister]);

  const stepTitle = t('common:application.step1.header');
  return (
    <>
      <FormSection
        header={stepTitle}
        withoutDivider
      />
      <CompanyInfoGrid />
      <EmployerErrorSummary />
      <FormSection columns={2}>
        <$Instructions>
          <p>
            {t('common:application.step1.instructionText')}
          </p>
        </$Instructions>
        <p/>
        <TextInput
          id="contact_person_name"
          validation={{ required: true, maxLength: 256 }}
          autoComplete="name"
        />
        <TextInput
          id="contact_person_email"
          validation={{
            required: true,
            maxLength: 254,
            pattern: EMAIL_REGEX,
          }}
          autoComplete="work email"
        />
        <TextInput
          id="contact_person_phone_number"
          validation={{ required: true, maxLength: 64 }}
          autoComplete="work tel"
        />
        <TextInput
          id="street_address"
          validation={{ required: true, maxLength: 256 }}
        />
        <IbanInput id="bank_account_number" />
        <div
          onKeyUpCapture={(event) => {
            if (event.key === 'Enter') {
              saveCurrentOfficeInputValue();
            }
          }}
        >
          <Search
            id="office"
            css={{ maxWidth: '600px !important' }}
            texts={searchTexts}
            onSearch={onSearchOffices}
            onFocus={() => {
              hasInteractedWithOfficeRef.current = true;
            }}
            onSend={(value) => {
              hasInteractedWithOfficeRef.current = true;
              setOfficeValue(normalizeOfficeValue(value));
            }}
            onChange={(event) => {
              // hds-react@6.0.5 Search fires a synthetic `{ target: { value } }`
              // onChange (without `nativeEvent`) whenever internal `metaData.search`
              // differs from the controlled `value` prop on initial load, which
              // would wipe saved office values and mark the form dirty.
              if (
                !('nativeEvent' in event) &&
                !hasInteractedWithOfficeRef.current
              ) {
                return;
              }
              hasInteractedWithOfficeRef.current = true;
              setOfficeValue(event.target.value);
            }}
            value={officeInputValue}
          />
        </div>
        <TextInput id="cost_center" validation={{ maxLength: 50 }} />
        {isForeignIban && (
          <>
            <$GridCell $colSpan={2}>
              <div data-testid="foreign-iban-notification">
                <HdsNotification
                  type="info"
                  label={t(
                    'common:application.step1.employment_section.foreign_iban_notification_label'
                  )}
                >
                  <Trans
                    i18nKey="common:application.step1.employment_section.foreign_iban_note"
                    components={{
                      anchor: (
                        <LinkText href="#summer_vouchers.0.payslip">
                          {null}
                        </LinkText>
                      ),
                    }}
                  />
                </HdsNotification>
              </div>
            </$GridCell>
            <TextInput
              id="payee_name"
              validation={{ required: isForeignIban, maxLength: 256 }}
            />
            <TextInput
              id="payee_address"
              validation={{ required: isForeignIban, maxLength: 512 }}
            />
            <TextInput
              id="bank_swift_bic_code"
              validation={{ required: isForeignIban, maxLength: 11 }}
            />
            <TextInput
              id="bank_name"
              validation={{ required: isForeignIban, maxLength: 256 }}
            />
            <TextInput
              id="bank_address"
              validation={{ required: isForeignIban, maxLength: 512 }}
            />
          </>
        )}
      </FormSection>
    </>
  );
};

export default EmployerForm;
