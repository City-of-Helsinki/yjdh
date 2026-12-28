import React from 'react';
import { convertToUIDateAndTimeFormat } from 'shared/utils/date.utils';

import type { HandlerNote } from '../../types/note';
import { $Message } from './EmployerApplicationHandlerView.sc';

type Props = {
  messages?: HandlerNote[];
};

const EmployerApplicationMessageList: React.FC<Props> = ({ messages }) =>
  messages?.map((message) => (
    <$Message key={message.id} $fromEmployer={message.from_employer}>
      <p className="message-date">
        {convertToUIDateAndTimeFormat(message.created_at)}
      </p>
      <p className="message-author">{message.author_name}</p>
      <div className="message-content">
        {message.content.split('\n').map((line, index) => (
          <React.Fragment
            key={[
              ...line.replace(/\s+/g, '-'),
              ['-'],
              ...index.toString(),
            ].join('')}
          >
            <p className="message-line">{line}</p>
          </React.Fragment>
        ))}
      </div>
    </$Message>
  )) ?? null;

export default EmployerApplicationMessageList;
