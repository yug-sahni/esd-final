import { request } from './client';

// Student (NORMAL USER) endpoints
export const getMyRoom = () => request('/api/student/room');
export const getAvailableRooms = () => request('/api/student/available-rooms');
