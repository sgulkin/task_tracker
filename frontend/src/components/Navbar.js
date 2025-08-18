import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Home, Calendar, List, Plus, LogOut, User } from 'lucide-react';
import './Navbar.css';

const Navbar = ({ user, onLogout }) => {
  const location = useLocation();

  const isActive = (path) => {
    return location.pathname === path;
  };

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <div className="navbar-brand">
          <Link to="/" className="navbar-logo">
            📌 Task Tracker
          </Link>
        </div>

        <div className="navbar-menu">
          <Link 
            to="/" 
            className={`navbar-link ${isActive('/') ? 'active' : ''}`}
          >
            <Home size={20} />
            <span>Главная</span>
          </Link>

          <Link 
            to="/calendar" 
            className={`navbar-link ${isActive('/calendar') ? 'active' : ''}`}
          >
            <Calendar size={20} />
            <span>Календарь</span>
          </Link>

          <Link 
            to="/tasks" 
            className={`navbar-link ${isActive('/tasks') ? 'active' : ''}`}
          >
            <List size={20} />
            <span>Задачи</span>
          </Link>

          <Link 
            to="/new-task" 
            className={`navbar-link ${isActive('/new-task') ? 'active' : ''}`}
          >
            <Plus size={20} />
            <span>Новая задача</span>
          </Link>
        </div>

        <div className="navbar-user">
          <div className="user-info">
            <User size={16} />
            <span>{user.name}</span>
          </div>
          <button onClick={onLogout} className="navbar-logout">
            <LogOut size={16} />
            <span>Выйти</span>
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
