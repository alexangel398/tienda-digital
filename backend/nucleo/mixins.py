class TiendaPropiaMixin:
    """Para vistas DRF del panel: todo queda limitado a la tienda del usuario.

    Usar junto con el permiso EsDueno y con modelos que hereden de ModeloDeTienda:

        class CategoriaViewSet(TiendaPropiaMixin, ModelViewSet):
            permission_classes = [EsDueno]
    """

    def get_queryset(self):
        return super().get_queryset().de_tienda(self.request.user.negocio)

    def perform_create(self, serializer):
        serializer.save(negocio=self.request.user.negocio)
