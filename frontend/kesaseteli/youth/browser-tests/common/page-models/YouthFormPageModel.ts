import { type Locator, expect } from '@playwright/test';
import type { Language } from 'shared/i18n/i18n';

import { getAgeThisYearFromSsn } from '../factories/ssn';
import { getYouthText } from '../translations/youthText';
import type { YouthApplicationFormInput } from '../types/youthApplication';
import { BasePageModel } from './BasePageModel';

export type YouthTextFieldName =
  | 'first_name'
  | 'last_name'
  | 'social_security_number'
  | 'postcode'
  | 'unlistedSchool'
  | 'phone_number'
  | 'email';

const YOUTH_TEXT_FIELD_LABELS: Record<
  Language,
  Record<YouthTextFieldName, string>
> = {
  fi: {
    first_name: 'Etunimi',
    last_name: 'Sukunimi',
    social_security_number: 'Henkilötunnus',
    postcode: 'Postinumero',
    unlistedSchool: 'Koulun nimi',
    phone_number: 'Puhelinnumero',
    email: 'Sähköpostiosoite',
  },
  sv: {
    first_name: 'Förnamn',
    last_name: 'Efternamn',
    social_security_number: 'Personbeteckning',
    postcode: 'Post nummer',
    unlistedSchool: 'Skolans namn',
    phone_number: 'Telefonnummer',
    email: 'E-postadress',
  },
  en: {
    first_name: 'First name',
    last_name: 'Last name',
    social_security_number: 'Personal identity code',
    postcode: 'Postal code',
    unlistedSchool: 'Name of the school',
    phone_number: 'Phone number',
    email: 'Email address',
  },
};

export class YouthFormPageModel extends BasePageModel {
  get form(): Locator {
    return this.mainLandmark.getByTestId('youth-form');
  }

  getTextField(name: YouthTextFieldName, lang: Language = 'fi'): Locator {
    return this.form.getByLabel(YOUTH_TEXT_FIELD_LABELS[lang][name]);
  }

  getSchoolsDropdownButton(lang: Language = 'fi'): Locator {
    return this.form.getByRole('button', {
      name: new RegExp(
        getYouthText('youthApplication.form.selectedSchool', { lang }),
        'i'
      ),
    });
  }

  getSchoolsFilterInput(lang: Language = 'fi'): Locator {
    return this.form.getByRole('combobox', {
      name: new RegExp(
        getYouthText('youthApplication.form.schoolsFilterLabel', { lang }),
        'i'
      ),
    });
  }

  getUnlistedSchoolCheckbox(lang: Language = 'fi'): Locator {
    return this.form.getByRole('checkbox', {
      name: new RegExp(
        getYouthText('youthApplication.form.is_unlisted_school', { lang }),
        'i'
      ),
    });
  }

  getTermsCheckbox(): Locator {
    return this.form.getByRole('checkbox', {
      name: /käyttöehdot|användningsvillkor|terms of service/i,
    });
  }

  getSendButton(lang: Language = 'fi'): Locator {
    return this.form.getByRole('button', {
      name: getYouthText('youthApplication.form.sendButton', { lang }),
      exact: true,
    });
  }

  getCheckNotificationHeading(lang: Language = 'fi'): Locator {
    return this.form.getByRole('heading', {
      name: getYouthText('youthApplication.checkNotification.label', { lang }),
    });
  }

  getForceSubmitButton(lang: Language = 'fi'): Locator {
    return this.form.getByRole('button', {
      name: getYouthText('youthApplication.form.forceSubmitLink', { lang }),
      exact: true,
    });
  }

  async goto(lang: Language = 'fi'): Promise<void> {
    const path = lang === 'fi' ? '/' : `/${lang}`;
    await this.page.goto(path);
  }

  async expectLoaded(lang: Language = 'fi'): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(this.form).toBeVisible({ timeout: 15_000 });
    await expect(
      this.mainLandmark.getByRole('heading', {
        name: getYouthText('youthApplication.title', { lang }),
      })
    ).toBeVisible();
    // Wait until schools list has finished loading and dropdown is enabled.
    await expect(this.getSchoolsDropdownButton(lang)).toBeEnabled();
    await expect(this.form.getByRole('radio').first()).toBeVisible();
  }

  async expectApplicationNotOpen(lang: Language = 'fi'): Promise<void> {
    await this.expectCoreLandmarksVisible();
    await expect(
      this.mainLandmark.getByRole('heading', {
        name: getYouthText('youthApplication.applicationNotOpen', { lang }),
      })
    ).toBeVisible();
  }

  async expectTargetGroupsError(lang: Language = 'fi'): Promise<void> {
    await expect(
      this.form.getByText(
        getYouthText('youthApplication.form.targetGroupsError', { lang })
      )
    ).toBeVisible();
  }

  async fillTextField(
    name: YouthTextFieldName,
    value: string,
    lang: Language = 'fi'
  ): Promise<void> {
    const field = this.getTextField(name, lang);
    await field.fill(value);
  }

  async selectListedSchool(
    schoolName: string,
    lang: Language = 'fi'
  ): Promise<void> {
    const dropdownButton = this.getSchoolsDropdownButton(lang);
    await dropdownButton.click();
    const filterInput = this.getSchoolsFilterInput(lang);
    await expect(filterInput).toBeVisible();
    await filterInput.fill(schoolName);
    const option = this.form.getByRole('option', { name: schoolName }).first();
    await expect(option).toBeVisible();
    await option.click();
    await expect(dropdownButton).toContainText(schoolName);
    if (await filterInput.isVisible().catch(() => false)) {
      await dropdownButton.click();
    }
    await expect(filterInput).toBeHidden();
  }

  async toggleUnlistedSchool(lang: Language = 'fi'): Promise<void> {
    await this.getUnlistedSchoolCheckbox(lang).click();
  }

  async selectTargetGroupByIndex(index: number): Promise<void> {
    const radios = this.form.getByRole('radio');
    const count = await radios.count();
    const safeIndex = Math.min(index, Math.max(0, count - 1));
    const radio = radios.nth(safeIndex);
    const radioId = await radio.getAttribute('id');
    await (radioId
      ? this.form.locator(`label[for="${radioId}"]`).click()
      : radio.check());
    await expect(radio).toBeChecked();
  }

  async selectTargetGroupForSsn(
    ssn: string,
    explicitIndex?: number
  ): Promise<void> {
    const age = getAgeThisYearFromSsn(ssn);
    const index = explicitIndex ?? (age === 17 ? 1 : 0);
    await this.selectTargetGroupByIndex(index);
  }

  async acceptTerms(): Promise<void> {
    const checkbox = this.getTermsCheckbox().first();
    if (!(await checkbox.isChecked())) {
      await checkbox.click();
    }
  }

  async clickSend(lang: Language = 'fi'): Promise<void> {
    await this.getSendButton(lang).click();
  }

  async clickForceSubmit(lang: Language = 'fi'): Promise<void> {
    await this.getForceSubmitButton(lang).click();
  }

  async expectCheckNotificationVisible(lang: Language = 'fi'): Promise<void> {
    await expect(this.getCheckNotificationHeading(lang)).toBeVisible();
  }

  async fillForm(
    application: YouthApplicationFormInput,
    lang: Language = 'fi'
  ): Promise<void> {
    await this.expectLoaded(lang);
    await this.fillTextField('first_name', application.first_name, lang);
    await this.fillTextField('last_name', application.last_name, lang);
    await this.fillTextField(
      'social_security_number',
      application.social_security_number,
      lang
    );
    await this.fillTextField('postcode', application.postcode, lang);

    if (application.is_unlisted_school) {
      await this.toggleUnlistedSchool(lang);
      await this.fillTextField('unlistedSchool', application.school, lang);
    } else {
      await this.selectListedSchool(application.school, lang);
    }

    await this.selectTargetGroupForSsn(
      application.social_security_number,
      application.targetGroupIndex
    );
    await this.fillTextField('phone_number', application.phone_number, lang);
    await this.fillTextField('email', application.email, lang);
    await this.acceptTerms();
  }

  async submitApplication(
    application: YouthApplicationFormInput,
    lang: Language = 'fi'
  ): Promise<void> {
    await this.fillForm(application, lang);
    await this.clickSend(lang);
  }
}
