import { ButtonSize, ButtonVariant, IconPenLine, IconTrash } from 'hds-react';
import { useTranslation } from 'next-i18next';
import React, { useEffect, useState } from 'react';
import Button from 'shared/components/button/Button';
import showSuccessToast from 'shared/components/toast/show-success-toast';
import { Language } from 'shared/i18n/i18n';

import { useHandlerPermissions } from '../../contexts/HandlerPermissionsContext';
import useDeleteNoteMutation from '../../hooks/backend/useDeleteNoteMutation';
import useUpdateNoteMutation from '../../hooks/backend/useUpdateNoteMutation';
import useUser from '../../hooks/useUser';
import { HandlerNote, NoteType, UpdateNotePayload } from '../../types/note';
import DeleteNoteDialog from './DeleteNoteDialog';
import {
  $ButtonText,
  $NoteActions,
  $NoteCardContainer,
  $NoteContent,
} from './NoteCard.sc';
import NoteForm from './NoteForm';

type Props = {
  note: HandlerNote;
  parentApplicationId?: string;
  applicationLanguage?: Language;
};

const modifiableForTime = 24 * 60 * 60 * 1000; // 24 hours in milliseconds

const NoteCard: React.FC<Props> = ({
  note,
  parentApplicationId,
  applicationLanguage,
}) => {
  const { t } = useTranslation();
  const { user } = useUser();
  const { hasNotePermission } = useHandlerPermissions();
  const currentUserId = user?.id;
  const isAuthor =
    Boolean(currentUserId) && note.author_username === currentUserId;
  const createdAtMs = new Date(note.created_at).getTime();
  const [nowMs, setNowMs] = useState(() => Date.now());
  const isModifiableDate =
    nowMs >= createdAtMs && nowMs - createdAtMs < modifiableForTime;

  const canEditOrDelete =
    isAuthor &&
    !note.from_employer &&
    isModifiableDate &&
    hasNotePermission(note.target_type, note.note_type);

  const [isEditing, setIsEditing] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);

  useEffect(() => {
    const millisecondsUntilExpiration =
      createdAtMs + modifiableForTime - Date.now();
    const timeoutId =
      millisecondsUntilExpiration > 0
        ? window.setTimeout(
            () => setNowMs(Date.now()),
            millisecondsUntilExpiration
          )
        : null;

    return () => {
      if (timeoutId !== null) window.clearTimeout(timeoutId);
    };
  }, [createdAtMs]);

  const updateMutation = useUpdateNoteMutation(
    note.id,
    note.target_type,
    note.target_id,
    parentApplicationId
  );

  const deleteMutation = useDeleteNoteMutation(
    note.target_type,
    note.target_id,
    parentApplicationId,
    {
      onSuccess: () => {
        setIsDeleteDialogOpen(false);
        const toastTitle =
          note.note_type === NoteType.EXTERNAL_MESSAGE
            ? t('common:handlerNotes.deleteMessageSuccess')
            : t('common:handlerNotes.deleteNoteSuccess');
        showSuccessToast(toastTitle, '');
      },
    }
  );

  const handleDeleteConfirm = (): void => {
    deleteMutation.mutate(note.id);
  };

  return (
    <$NoteCardContainer>
      {isEditing ? (
        <NoteForm
          initialNote={note}
          targetType={note.target_type}
          targetId={note.target_id}
          isLoading={updateMutation.isPending}
          onSubmit={(payload, onSuccess) =>
            updateMutation.mutate(payload as UpdateNotePayload, {
              onSuccess: () => {
                onSuccess();
                const toastTitle =
                  payload.note_type === NoteType.EXTERNAL_MESSAGE
                    ? t('common:handlerNotes.editMessageSuccess')
                    : t('common:handlerNotes.editNoteSuccess');
                showSuccessToast(toastTitle, '');
              },
            })
          }
          onCancel={() => setIsEditing(false)}
          applicationLanguage={applicationLanguage}
        />
      ) : (
        <>
          <$NoteContent>{note.content}</$NoteContent>
          {canEditOrDelete && (
            <$NoteActions>
              {/*
                $ButtonText visually hides the label text on mobile view to prevent layout breaking/wrapping,
                while the button's aria-label ensures the action remains fully accessible to screen readers.
              */}
              <Button
                variant={ButtonVariant.Supplementary}
                size={ButtonSize.Small}
                iconStart={<IconPenLine aria-hidden />}
                onClick={() => setIsEditing(true)}
                data-testid={`note-edit-button-${note.id}`}
                aria-label={t('common:handlerNotes.editNote')}
              >
                <$ButtonText>{t('common:handlerNotes.editNote')}</$ButtonText>
              </Button>
              <Button
                variant={ButtonVariant.Supplementary}
                size={ButtonSize.Small}
                iconStart={<IconTrash color="var(--color-brick)" aria-hidden />}
                onClick={() => setIsDeleteDialogOpen(true)}
                data-testid={`note-delete-button-${note.id}`}
                aria-label={t('common:handlerNotes.deleteNote')}
              >
                <$ButtonText>{t('common:handlerNotes.deleteNote')}</$ButtonText>
              </Button>
            </$NoteActions>
          )}
        </>
      )}

      {isDeleteDialogOpen && (
        <DeleteNoteDialog
          id={note.id}
          isOpen={isDeleteDialogOpen}
          onClose={() => setIsDeleteDialogOpen(false)}
          onConfirm={handleDeleteConfirm}
          isDeleting={deleteMutation.isPending}
        />
      )}
    </$NoteCardContainer>
  );
};

export default NoteCard;
