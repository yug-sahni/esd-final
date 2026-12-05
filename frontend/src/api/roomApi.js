import { request } from './client';

// Estate employee (ADMIN) endpoints
export const getRooms = (filters) => request('/api/rooms', { params: filters });
export const getRoomFilterOptions = () => request('/api/rooms/filters');
export const getStudentsWithoutRoom = () => request('/api/students/without-room');

export const allocateRoom = (roomId, studentId) =>
  request(`/api/rooms/${roomId}/allocation`, { method: 'POST', body: { studentId } });

export const reallocateRoom = (roomId, studentId) =>
  request(`/api/rooms/${roomId}/allocation`, { method: 'PUT', body: { studentId } });

export const vacateRoom = (roomId) => request(`/api/rooms/${roomId}/allocation`, { method: 'DELETE' });

export const transferRoom = (roomId, targetRoomId) =>
  request(`/api/rooms/${roomId}/transfer`, { method: 'POST', body: { targetRoomId } });
