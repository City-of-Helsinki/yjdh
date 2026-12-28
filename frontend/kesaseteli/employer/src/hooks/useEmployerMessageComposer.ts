import { useCallback, useRef, useState } from 'react';

import useSendMessageMutation from './backend/useSendMessageMutation';

export type EmployerMessageComposer = {
  draft: string;
  onDraftChange: (value: string) => void;
  isPending: boolean;
  submitMessage: (content: string) => void;
};

const useEmployerMessageComposer = (
  applicationId: string
): EmployerMessageComposer => {
  const [draft, setDraft] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const draftRef = useRef(draft);
  const isSubmittingRef = useRef(false);
  const { mutate: sendMessage, isPending } =
    useSendMessageMutation(applicationId);

  const updateDraft = useCallback((value: string) => {
    draftRef.current = value;
    setDraft(value);
  }, []);

  const submitMessage = useCallback(
    (content: string) => {
      if (!content.trim() || isSubmittingRef.current) return;

      isSubmittingRef.current = true;
      setIsSubmitting(true);
      sendMessage(
        { content: content.trim() },
        {
          onSuccess: () => {
            if (draftRef.current === content) {
              updateDraft('');
            }
            isSubmittingRef.current = false;
            setIsSubmitting(false);
          },
          onError: () => {
            isSubmittingRef.current = false;
            setIsSubmitting(false);
          },
        }
      );
    },
    [sendMessage, updateDraft]
  );

  return {
    draft,
    onDraftChange: updateDraft,
    isPending: isPending || isSubmitting,
    submitMessage,
  };
};

export default useEmployerMessageComposer;
