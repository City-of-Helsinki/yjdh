import { SelectionGroup, TextArea } from 'hds-react';
import styled, { DefaultTheme } from 'styled-components';

export const $FormContainer = styled.form`
  border: 1px solid var(--color-black-10);
  background-color: var(--color-black-5);
  padding: var(--spacing-m);
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  margin: var(--spacing-s);
`;

export const $Instructions = styled.div`
  h3 {
    font-size: var(--fontsize-heading-s);
    font-weight: var(--fontweight-bold);
    margin-bottom: 0;
  }

  p {
    font-size: var(--fontsize-body-m);
  }
`;

export const $TextArea = styled(TextArea)`
  margin-bottom: var(--spacing-3-xs);

  & > div {
    background-color: var(--color-white);
  }
`;

export const $CharCounter = styled.small<{ $isNearLimit: boolean }>`
  display: block;
  text-align: right;
  color: ${({ $isNearLimit }) =>
    $isNearLimit ? 'var(--color-error)' : 'var(--color-black-60)'};
  font-size: var(--fontsize-body-xs);
`;

export const $Toolbar = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--spacing-m);
  margin-top: var(--spacing-s);
  flex-wrap: wrap;

  @media (max-width: ${({ theme }: { theme: DefaultTheme }) =>
      theme.breakpoints.m}) {
    flex-direction: column;
    align-items: stretch;
    gap: var(--spacing-s);
  }
`;

export const $FormActions = styled.div`
  display: flex;
  gap: var(--spacing-s);

  @media (max-width: ${({ theme }: { theme: DefaultTheme }) =>
      theme.breakpoints.m}) {
    flex-direction: column-reverse;
    align-items: stretch;
    width: 100%;

    & > * {
      width: 100%;
    }
  }
`;

export const $TypeGroup = styled(SelectionGroup)`
  margin-bottom: var(--spacing-s);
`;

export const $HiddenFileInput = styled.input`
  display: none;
`;

export const $AttachmentList = styled.ul`
  list-style: none;
  margin: var(--spacing-s) 0 0;
  padding: 0;

  li {
    display: flex;
    justify-content: space-between;
    gap: var(--spacing-s);
    padding: var(--spacing-3-xs) var(--spacing-xs);
    background-color: var(--color-white);
    border: 1px solid var(--color-black-20);
    margin-bottom: var(--spacing-3-xs);
  }

  button[class*='attachment-link'] {
    background: none;
    border: none;
    padding: 0;
    color: var(--color-bus);
    text-decoration: underline;
    cursor: pointer;
    font: inherit;
  }
`;
