/**
 * VibeStream DataContext
 * React Context for DataStore - allows components to access data store
 */
import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { DataStore, getDataStore } from './DataStore';

// Create context
const DataContext = createContext<DataStore | null>(null);

// Props for the provider component
interface DataProviderProps {
  children: ReactNode;
}

/**
 * Provider component that makes the data store available throughout the app
 */
export const DataProvider: React.FC<DataProviderProps> = ({ children }) => {
  const [dataStore] = useState<DataStore>(() => getDataStore());
  
  return (
    <DataContext.Provider value={dataStore}>
      {children}
    </DataContext.Provider>
  );
};

/**
 * Hook that lets components access the data store
 */
export const useDataStore = (): DataStore => {
  const context = useContext(DataContext);
  if (!context) {
    throw new Error('useDataStore must be used within a DataProvider');
  }
  return context;
};