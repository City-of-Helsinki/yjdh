import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import renderComponent from 'kesaseteli-shared/__tests__/utils/components/render-component';
import React from 'react';
import useLocale from 'shared/hooks/useLocale';

import { fakeNotes } from '../../../__tests__/utils/backend/fake-notes';
import { NoteTargetType, NoteType } from '../../../types/note';
import NoteForm from '../NoteForm';

jest.mock('shared/hooks/useLocale', () => jest.fn());

const mockUseMessageTemplatesQuery = jest.fn();
jest.mock('kesaseteli/handler/hooks/backend/useMessageTemplatesQuery', () => ({
  __esModule: true,
  default: (targetGroup: string, lang?: string) =>
    mockUseMessageTemplatesQuery(targetGroup, lang),
}));

let currentPermissions = {
  canAddAttachmentComments: true,
  canAddExternalMessage: true,
  canRequestAdditionalInfo: true,
};

jest.mock('kesaseteli/handler/contexts/HandlerPermissionsContext', () => ({
  useHandlerPermissions: () => ({
    ...currentPermissions,
    hasNotePermission: (targetType: string, noteType: string) =>
      (targetType !== 'attachment' ||
        currentPermissions.canAddAttachmentComments) &&
      (noteType !== 'external_message' ||
        currentPermissions.canAddExternalMessage),
  }),
}));

describe('NoteForm', () => {
  const mockSubmit = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
    (useLocale as jest.Mock).mockReturnValue('fi');
    currentPermissions = {
      canAddAttachmentComments: true,
      canAddExternalMessage: true,
      canRequestAdditionalInfo: true,
    };
    mockUseMessageTemplatesQuery.mockImplementation((targetGroup: string) => ({
      data:
        targetGroup === 'employer'
          ? [
              {
                id: '1',
                tag: 'missing_signatures',
                heading: 'Employer Template Heading',
                text: 'Employer Template Text',
                target_group: 'employer',
                language: 'fi',
              },
              {
                id: '1b',
                tag: 'thank_you',
                heading: 'Thank You Template Heading',
                text: 'Employer Template Text',
                target_group: 'employer',
                language: 'fi',
              },
            ]
          : [
              {
                id: '2',
                tag: 'not_from_helsinki',
                heading: 'Youth Template Heading',
                text: 'Youth Template Text',
                target_group: 'youth',
                language: 'fi',
              },
            ],
      isLoading: false,
    }));
  });

  describe('Create Mode', () => {
    it('renders correctly and has INTERNAL pre-selected', () => {
      renderComponent(
        <NoteForm
          targetType={NoteTargetType.YOUTH_APPLICATION}
          targetId="app-1"
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      expect(
        screen.getByRole('form', { name: /lisää huomio/i })
      ).toBeInTheDocument();

      const textArea = screen.getByLabelText(/kirjoita huomio/i);
      expect(textArea).toBeInTheDocument();

      const internalRadio = screen.getByLabelText(/sisäinen huomio/i);
      const externalRadio = screen.getByLabelText(/ulkoinen viesti/i);
      expect(internalRadio).toBeChecked();
      expect(externalRadio).not.toBeChecked();

      const importantCheckbox = screen.getByLabelText(/merkitse tärkeäksi/i);
      expect(importantCheckbox).not.toBeChecked();
    });

    it('submits form with correct inputs', async () => {
      renderComponent(
        <NoteForm
          targetType={NoteTargetType.YOUTH_APPLICATION}
          targetId="app-1"
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      const textArea = screen.getByLabelText(/kirjoita huomio/i);
      await userEvent.type(textArea, 'New test note');

      const importantCheckbox = screen.getByLabelText(/merkitse tärkeäksi/i);
      await userEvent.click(importantCheckbox);

      const submitBtn = screen.getByRole('button', {
        name: /lisää huomio/i,
      });
      await userEvent.click(submitBtn);

      expect(mockSubmit).toHaveBeenCalledWith(
        {
          target_type: NoteTargetType.YOUTH_APPLICATION,
          target_id: 'app-1',
          content: 'New test note',
          note_type: NoteType.INTERNAL,
          is_important: true,
        },
        expect.any(Function)
      );
    });

    it('submit button is disabled when content is empty', () => {
      renderComponent(
        <NoteForm
          targetType={NoteTargetType.YOUTH_APPLICATION}
          targetId="app-1"
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      const submitBtn = screen.getByRole('button', {
        name: /lisää huomio/i,
      });
      expect(submitBtn).toBeDisabled();
    });

    it('shows live remaining character counter', async () => {
      renderComponent(
        <NoteForm
          targetType={NoteTargetType.YOUTH_APPLICATION}
          targetId="app-1"
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      expect(screen.getByText('4 096 / 4 096')).toBeInTheDocument();

      const textArea = screen.getByLabelText(/kirjoita huomio/i);
      await userEvent.type(textArea, 'abc');

      expect(screen.getByText('4 093 / 4 096')).toBeInTheDocument();
    });

    it('renders a notification if targetType is ATTACHMENT and canAddAttachmentComments is false', () => {
      currentPermissions = {
        canAddAttachmentComments: false,
        canAddExternalMessage: true,
        canRequestAdditionalInfo: true,
      };

      renderComponent(
        <div data-testid="wrapper">
          <NoteForm
            targetType={NoteTargetType.ATTACHMENT}
            targetId="app-1"
            onSubmit={mockSubmit}
            isLoading={false}
          />
        </div>
      );

      expect(
        screen.getByText(
          /et voi lisätä huomioita, koska et ole hakemuksen käsittelijä/i
        )
      ).toBeInTheDocument();
    });

    it('disables external message radio if canAddExternalMessage is false', () => {
      currentPermissions = {
        canAddAttachmentComments: true,
        canAddExternalMessage: false,
        canRequestAdditionalInfo: false,
      };

      renderComponent(
        <NoteForm
          targetType={NoteTargetType.YOUTH_APPLICATION}
          targetId="app-1"
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      const externalRadio = screen.getByLabelText(/ulkoinen viesti/i);
      expect(externalRadio).toBeDisabled();

      expect(
        screen.getByText(
          /vain hakemuksen käsittelijä voi lähettää ulkoisia viestejä/i
        )
      ).toBeInTheDocument();
    });

    it('populates employer message templates and sets content on template select', async () => {
      renderComponent(
        <NoteForm
          targetType={NoteTargetType.EMPLOYER_APPLICATION}
          targetId="emp-1"
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      const externalRadio = screen.getByLabelText(/ulkoinen viesti/i);
      await userEvent.click(externalRadio);

      expect(mockUseMessageTemplatesQuery).toHaveBeenCalledWith(
        'employer',
        undefined
      );

      const selectButton = screen.getByRole('combobox', {
        name: /valitse viestipohja/i,
      });
      await userEvent.click(selectButton);

      const option = await screen.findByRole('option', {
        name: /employer template heading/i,
      });
      await userEvent.click(option);

      const textArea = screen.getByLabelText(/kirjoita huomio/i);
      expect(textArea).toHaveValue('Employer Template Text');
    });

    it('passes applicationLanguage to message templates query when provided', async () => {
      renderComponent(
        <NoteForm
          targetType={NoteTargetType.EMPLOYER_APPLICATION}
          targetId="emp-1"
          onSubmit={mockSubmit}
          isLoading={false}
          applicationLanguage="fi"
        />
      );

      const externalRadio = screen.getByLabelText(/ulkoinen viesti/i);
      await userEvent.click(externalRadio);

      expect(mockUseMessageTemplatesQuery).toHaveBeenCalledWith(
        'employer',
        'fi'
      );
    });

    it.each(['sv', 'en'])(
      'shows Finnish templates for an application with language %s',
      async (applicationLanguage) => {
        renderComponent(
          <NoteForm
            targetType={NoteTargetType.EMPLOYER_APPLICATION}
            targetId="emp-1"
            onSubmit={mockSubmit}
            isLoading={false}
            applicationLanguage={applicationLanguage}
          />
        );

        await userEvent.click(screen.getByLabelText(/ulkoinen viesti/i));

        expect(mockUseMessageTemplatesQuery).toHaveBeenCalledWith(
          'employer',
          applicationLanguage
        );

        await userEvent.click(
          screen.getByRole('combobox', { name: /valitse viestipohja/i })
        );
        await userEvent.click(
          await screen.findByRole('option', {
            name: /employer template heading/i,
          })
        );

        expect(screen.getByLabelText(/kirjoita huomio/i)).toHaveValue(
          'Employer Template Text'
        );
      }
    );

    it('populates youth message templates and sets content on template select', async () => {
      renderComponent(
        <NoteForm
          targetType={NoteTargetType.YOUTH_APPLICATION}
          targetId="youth-1"
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      const externalRadio = screen.getByLabelText(/ulkoinen viesti/i);
      await userEvent.click(externalRadio);

      expect(mockUseMessageTemplatesQuery).toHaveBeenCalledWith(
        'youth',
        undefined
      );

      const selectButton = screen.getByRole('combobox', {
        name: /valitse viestipohja/i,
      });
      await userEvent.click(selectButton);

      const option = await screen.findByRole('option', {
        name: /youth template heading/i,
      });
      await userEvent.click(option);

      const textArea = screen.getByLabelText(/kirjoita huomio/i);
      expect(textArea).toHaveValue('Youth Template Text');
    });

    it('toggles additional info requested checkbox by template tag and selects by id', async () => {
      renderComponent(
        <NoteForm
          targetType={NoteTargetType.EMPLOYER_APPLICATION}
          targetId="emp-1"
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      await userEvent.click(screen.getByLabelText(/ulkoinen viesti/i));
      const checkbox = screen.getByLabelText(
        /siirrä hakemus "lisätietoja pyydetty" -tilaan/i
      );
      expect(checkbox).not.toBeChecked();

      const combobox = screen.getByRole('combobox', {
        name: /valitse viestipohja/i,
      });
      await userEvent.click(combobox);
      await userEvent.click(
        await screen.findByRole('option', {
          name: /employer template heading/i,
        })
      );
      expect(checkbox).toBeChecked();

      await userEvent.click(
        await screen.findByRole('option', {
          name: /thank you template heading/i,
        })
      );
      expect(checkbox).not.toBeChecked();
      expect(screen.getByLabelText(/kirjoita huomio/i)).toHaveValue(
        'Employer Template Text'
      );
    });
  });

  describe('Edit Mode', () => {
    const mockNote = fakeNotes(1)[0];

    it('initializes form with existing note data', () => {
      const note = {
        ...mockNote,
        content: 'Existing content',
        note_type: NoteType.INTERNAL,
        is_important: true,
      };

      renderComponent(
        <NoteForm
          initialNote={note}
          targetType={note.target_type}
          targetId={note.target_id}
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      const textArea = screen.getByLabelText(/muokkaa/i);
      expect(textArea).toHaveValue('Existing content');

      const internalRadio = screen.getByLabelText(/sisäinen huomio/i);
      const externalRadio = screen.getByLabelText(/ulkoinen viesti/i);
      expect(internalRadio).toBeChecked();
      expect(externalRadio).not.toBeChecked();

      const importantCheckbox = screen.getByLabelText(/merkitse tärkeäksi/i);
      expect(importantCheckbox).toBeChecked();

      expect(
        screen.getByRole('button', { name: /tallenna huomio/i })
      ).toBeInTheDocument();
    });

    it('submits updated content', async () => {
      renderComponent(
        <NoteForm
          initialNote={mockNote}
          targetType={mockNote.target_type}
          targetId={mockNote.target_id}
          onSubmit={mockSubmit}
          isLoading={false}
        />
      );

      const textArea = screen.getByLabelText(/muokkaa/i);
      await userEvent.clear(textArea);
      await userEvent.type(textArea, 'Updated text');

      const submitBtn = screen.getByRole('button', {
        name: /tallenna huomio/i,
      });
      await userEvent.click(submitBtn);

      expect(mockSubmit).toHaveBeenCalledWith(
        {
          content: 'Updated text',
          note_type: mockNote.note_type,
          is_important: mockNote.is_important,
        },
        expect.any(Function)
      );
    });

    it('renders nothing if editing external message and canAddExternalMessage is false', () => {
      currentPermissions = {
        canAddAttachmentComments: true,
        canAddExternalMessage: false,
        canRequestAdditionalInfo: false,
      };

      const note = {
        ...mockNote,
        note_type: NoteType.EXTERNAL_MESSAGE,
      };

      renderComponent(
        <div data-testid="wrapper">
          <NoteForm
            initialNote={note}
            targetType={note.target_type}
            targetId={note.target_id}
            onSubmit={mockSubmit}
            isLoading={false}
          />
        </div>
      );

      expect(screen.getByTestId('wrapper')).toBeEmptyDOMElement();
    });
  });
});
