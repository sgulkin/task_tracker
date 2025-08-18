import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import './Login.css';

const Login = ({ onLogin }) => {
  const navigate = useNavigate();

  useEffect(() => {
    // Обработчик авторизации через Telegram
    const handleTelegramAuth = (event) => {
      if (event.origin !== window.location.origin) return;
      
      const urlParams = new URLSearchParams(event.data);
      const telegramData = {
        id: urlParams.get('id'),
        first_name: urlParams.get('first_name'),
        last_name: urlParams.get('last_name'),
        username: urlParams.get('username'),
        photo_url: urlParams.get('photo_url'),
        auth_date: urlParams.get('auth_date'),
        hash: urlParams.get('hash')
      };

      // Проверяем, что данные пришли от Telegram
      if (telegramData.id && telegramData.hash) {
        // В реальном приложении здесь должна быть проверка hash
        // Для демонстрации просто сохраняем данные
        const userData = {
          telegram_id: parseInt(telegramData.id),
          name: telegramData.first_name + (telegramData.last_name ? ' ' + telegramData.last_name : ''),
          username: telegramData.username,
          photo_url: telegramData.photo_url
        };

        // Создаем пользователя в базе данных
        createUser(userData);
      }
    };

    // Добавляем обработчик сообщений
    window.addEventListener('message', handleTelegramAuth);

    return () => {
      window.removeEventListener('message', handleTelegramAuth);
    };
  }, []);

  const createUser = async (userData) => {
    try {
      const response = await fetch('/api/users/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      });

      if (response.ok) {
        const user = await response.json();
        onLogin(user);
        toast.success('Успешная авторизация!');
        navigate('/');
      } else {
        toast.error('Ошибка при создании пользователя');
      }
    } catch (error) {
      console.error('Error creating user:', error);
      toast.error('Ошибка сети');
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <h1>📌 Task Tracker</h1>
          <p>Войдите через Telegram для управления задачами</p>
        </div>
        
        <div className="login-content">
          <div className="telegram-login-widget">
            <script 
              async 
              src="https://telegram.org/js/telegram-widget.js?22" 
              data-telegram-login="TaskTrackerBot" 
              data-size="large" 
              data-auth-url="http://79.174.94.9:3002/auth"
              data-request-access="write">
            </script>
          </div>
          
          <div className="login-info">
            <h3>Возможности приложения:</h3>
            <ul>
              <li>📋 Создание и управление задачами</li>
              <li>📅 Календарный вид с цветовой кодировкой</li>
              <li>🔔 Автоматические напоминания</li>
              <li>🏷️ Категории задач</li>
              <li>📱 Интеграция с Telegram-ботом</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;
