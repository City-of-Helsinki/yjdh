import styled from 'styled-components';

export const $ErrorText = styled.div`
  color: ${(props) => props.theme.colors.error};
  font-weight: bold;
  grid-column: span 2;
`;
