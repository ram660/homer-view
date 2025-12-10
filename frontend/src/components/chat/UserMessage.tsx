/**
 * UserMessage - Display user messages
 */

import React from 'react';
import { Message } from '../../types/chat';
import { User } from 'lucide-react';

interface UserMessageProps {
  message: Message;
}

const UserMessage: React.FC<UserMessageProps> = ({ message }) => {
  return (
    <div className="flex justify-end gap-3">
      <div className="max-w-[70%]">
        {/* Images */}
        {message.images && message.images.length > 0 && (
          <div className="mb-2 grid grid-cols-2 gap-2">
            {message.images.map((img, idx) => (
              <img
                key={idx}
                src={img}
                alt={`Upload ${idx + 1}`}
                className="rounded-lg border border-gray-200 w-full h-32 object-cover"
              />
            ))}
          </div>
        )}
        
        {/* Text */}
        {message.content && (
          <div className="bg-gradient-to-br from-purple-500 to-pink-500 text-white rounded-2xl rounded-tr-sm px-4 py-3 shadow-md">
            <p className="whitespace-pre-wrap">{message.content}</p>
          </div>
        )}
      </div>
      
      {/* Avatar */}
      <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center flex-shrink-0">
        <User className="w-5 h-5 text-white" />
      </div>
    </div>
  );
};

export default UserMessage;

