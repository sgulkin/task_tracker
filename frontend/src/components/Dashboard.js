import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Calendar, List, CheckCircle, Clock, AlertTriangle } from 'lucide-react';
import toast from 'react-hot-toast';
import './Dashboard.css';

const Dashboard = ({ user }) => {
  const [stats, setStats] = useState({
    active: 0,
    completed: 0,
    overdue: 0,
    today: 0
  });
  const [recentTasks, setRecentTasks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, [user]);

  const fetchDashboardData = async () => {
    try {
      // Получаем статистику
      const [activeTasks, completedTasks, overdueTasks, todayTasks] = await Promise.all([
        fetch(`/api/tasks/${user.id}?status=active`).then(r => r.json()),
        fetch(`/api/tasks/${user.id}?status=completed`).then(r => r.json()),
        fetch(`/api/tasks/${user.id}?status=overdue`).then(r => r.json()),
        fetch(`/api/tasks/${user.id}?status=active`).then(r => r.json())
      ]);

      // Фильтруем задачи на сегодня
      const today = new Date().toDateString();
      const todayTasksFiltered = todayTasks.filter(task => 
        new Date(task.due_date).toDateString() === today
      );

      setStats({
        active: activeTasks.length,
        completed: completedTasks.length,
        overdue: overdueTasks.length,
        today: todayTasksFiltered.length
      });

      // Последние 5 активных задач
      setRecentTasks(activeTasks.slice(0, 5));
      setLoading(false);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Ошибка при загрузке данных');
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return '#3b82f6';
      case 'completed': return '#10b981';
      case 'overdue': return '#ef4444';
      case 'postponed': return '#f59e0b';
      default: return '#6b7280';
    }
  };

  if (loading) {
    return (
      <div className="dashboard-loading">
        <div className="spinner"></div>
        <p>Загрузка данных...</p>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>Добро пожаловать, {user.name}!</h1>
        <Link to="/new-task" className="btn btn-primary">
          <Plus size={20} />
          Новая задача
        </Link>
      </div>

      {/* Статистика */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon active">
            <Clock size={24} />
          </div>
          <div className="stat-content">
            <h3>{stats.active}</h3>
            <p>Активные задачи</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon completed">
            <CheckCircle size={24} />
          </div>
          <div className="stat-content">
            <h3>{stats.completed}</h3>
            <p>Выполненные</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon overdue">
            <AlertTriangle size={24} />
          </div>
          <div className="stat-content">
            <h3>{stats.overdue}</h3>
            <p>Просроченные</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon today">
            <Calendar size={24} />
          </div>
          <div className="stat-content">
            <h3>{stats.today}</h3>
            <p>На сегодня</p>
          </div>
        </div>
      </div>

      {/* Быстрые действия */}
      <div className="quick-actions">
        <h2>Быстрые действия</h2>
        <div className="actions-grid">
          <Link to="/calendar" className="action-card">
            <Calendar size={32} />
            <h3>Календарь</h3>
            <p>Просмотр задач в календаре</p>
          </Link>

          <Link to="/tasks" className="action-card">
            <List size={32} />
            <h3>Список задач</h3>
            <p>Управление всеми задачами</p>
          </Link>

          <Link to="/new-task" className="action-card">
            <Plus size={32} />
            <h3>Новая задача</h3>
            <p>Создать новую задачу</p>
          </Link>
        </div>
      </div>

      {/* Последние задачи */}
      <div className="recent-tasks">
        <div className="section-header">
          <h2>Последние задачи</h2>
          <Link to="/tasks" className="btn btn-secondary">Все задачи</Link>
        </div>

        {recentTasks.length > 0 ? (
          <div className="tasks-list">
            {recentTasks.map(task => (
              <div key={task.id} className="task-item">
                <div className="task-status" style={{ backgroundColor: getStatusColor(task.status) }}></div>
                <div className="task-content">
                  <h4>{task.title}</h4>
                  {task.description && <p>{task.description}</p>}
                  <span className="task-date">
                    {new Date(task.due_date).toLocaleDateString('ru-RU')}
                  </span>
                </div>
                <Link to={`/edit-task/${task.id}`} className="btn btn-small">
                  Редактировать
                </Link>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <p>У вас пока нет активных задач</p>
            <Link to="/new-task" className="btn btn-primary">
              Создать первую задачу
            </Link>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
