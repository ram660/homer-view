/**
 * MessageList - Displays chat messages
 */

import React from 'react';
import { Message } from '../../types/chat';
import UserMessage from './UserMessage';
import AssistantMessage from './AssistantMessage';

interface MessageListProps {
  messages: Message[];
}

const MessageList: React.FC<MessageListProps> = ({ messages }) => {
  return (
    <div className="space-y-6">
      {messages.map((message) => {
        if (message.role === 'user') {
          return <UserMessage key={message.id} message={message} />;
        } else if (message.role === 'assistant') {
          return <AssistantMessage key={message.id} message={message} />;
        }
        return null;
      })}
    </div>
  );
};

export default MessageList;

