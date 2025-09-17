    // ===== SISTEMA DE REGISTROS - INVENTARIO JP =====
    // Este archivo está preparado para conectarse con SQL Server
    // Los datos se cargarán dinámicamente desde la base de datos

    // Sistema de navegación entre secciones
        function showSection(sectionName) {
            // Ocultar todas las secciones
            const sections = document.querySelectorAll('.content-section');
            sections.forEach(section => section.classList.remove('active'));
            
            // Mostrar la sección seleccionada
            const targetSection = document.getElementById(`${sectionName}-section`);
            if (targetSection) {
                targetSection.classList.add('active');
            }
            
            // Actualizar botones de navegación
            const navButtons = document.querySelectorAll('.nav-button');
            navButtons.forEach(btn => btn.classList.remove('active'));
            
            const activeButton = document.querySelector(`[onclick="showSection('${sectionName}')"]`);
            if (activeButton) {
                activeButton.classList.add('active');
            }
        }

        // Cambiar vista entre tabla y tarjetas
        function switchView(view) {
            const toggleButtons = document.querySelectorAll('.toggle-btn');
            toggleButtons.forEach(btn => btn.classList.remove('active'));
            
            const activeToggle = document.querySelector(`[data-view="${view}"]`);
            if (activeToggle) {
                activeToggle.classList.add('active');
            }
            
            const tableView = document.getElementById('table-view');
            const cardsView = document.getElementById('cards-view');
            
            if (view === 'table') {
                tableView.style.display = 'block';
                cardsView.style.display = 'none';
            } else {
                tableView.style.display = 'none';
                cardsView.style.display = 'block';
            }
        }

        // Filtros
        function filterByDepartment(department) {
            console.log('Filtrar por departamento:', department);
            // Implementar lógica de filtrado
        }

        function filterByStatus(status) {
            console.log('Filtrar por estado:', status);
            // Implementar lógica de filtrado
        }

        // Paginación
        function changePage(direction) {
            console.log('Cambiar página:', direction);
            // Implementar lógica de paginación
        }

        // Acciones de registros
        function viewRecord(recordId) {
            document.getElementById('details-modal').style.display = 'block';
            console.log('Ver registro:', recordId);
        }

        function editRecord(recordId) {
            console.log('Editar registro:', recordId);
            alert(`Función de edición para ${recordId} será implementada en el backend`);
        }

        function deleteRecord(recordId) {
            if (confirm(`¿Está seguro de que desea eliminar el registro ${recordId}?`)) {
                console.log('Eliminar registro:', recordId);
                alert('Registro eliminado exitosamente');
            }
        }

        function closeModal() {
            document.getElementById('details-modal').style.display = 'none';
        }

        // Búsqueda avanzada
        function performAdvancedSearch() {
            const searchData = {
                id: document.getElementById('search-id').value,
                description: document.getElementById('search-description').value,
                category: document.getElementById('search-category').value,
                dateFrom: document.getElementById('search-date-from').value,
                dateTo: document.getElementById('search-date-to').value,
                valueMin: document.getElementById('search-value-min').value
            };
            
            console.log('Realizar búsqueda:', searchData);
            // Implementar lógica de búsqueda
        }

        function clearSearchForm() {
            document.getElementById('search-id').value = '';
            document.getElementById('search-description').value = '';
            document.getElementById('search-category').value = '';
            document.getElementById('search-date-from').value = '';
            document.getElementById('search-date-to').value = '';
            document.getElementById('search-value-min').value = '';
        }

        // Reportes
        function generateDepartmentReport() {
            alert('No hay datos disponibles para generar el reporte por departamento.\nSerá implementado cuando se conecte con SQL Server.');
        }

        function generateStatusReport() {
            alert('No hay datos disponibles para generar el reporte de estado.\nSerá implementado cuando se conecte con SQL Server.');
        }

        function generateValueReport() {
            alert('No hay datos disponibles para generar el reporte detallado.\nSerá implementado cuando se conecte con SQL Server.');
        }

        // Exportar registros
        function exportRecords() {
            alert('No hay registros disponibles para exportar.\nLa función de exportación estará disponible cuando se conecte con SQL Server.');
        }

        // Cerrar modal al hacer clic fuera
        window.onclick = function(event) {
            const modal = document.getElementById('details-modal');
            if (event.target === modal) {
                closeModal();
            }
        };

        // Inicialización
        document.addEventListener('DOMContentLoaded', function() {
            showSection('records');
            
            // TODO: Implementar conexión a SQL Server
            loadRecordsFromDatabase();
        });

        // ===== FUNCIONES PARA CONEXIÓN CON BASE DE DATOS =====
        // Estas funciones serán implementadas cuando se conecte con el backend
        
        function loadRecordsFromDatabase() {
            // TODO: Implementar llamada AJAX/Fetch a endpoint del servidor
            // Ejemplo: fetch('/api/records').then(response => response.json()).then(data => renderRecords(data));
            console.log('Preparado para cargar datos desde SQL Server');
        }

        function saveRecordToDatabase(recordData) {
            // TODO: Implementar guardado en base de datos
            console.log('Preparado para guardar en SQL Server:', recordData);
        }

        function updateRecordInDatabase(recordId, recordData) {
            // TODO: Implementar actualización en base de datos
            console.log('Preparado para actualizar en SQL Server:', recordId, recordData);
        }

        function deleteRecordFromDatabase(recordId) {
            // TODO: Implementar eliminación en base de datos
            console.log('Preparado para eliminar de SQL Server:', recordId);
        }