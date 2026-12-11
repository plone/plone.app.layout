from Acquisition import aq_inner
from plone.app.dexterity import _
from plone.app.layout.contenttypes.folder import content_filter
from plone.base.batch import Batch
from plone.base.interfaces import ISecuritySchema
from plone.base.utils import safe_int
from plone.registry.interfaces import IRegistry
from Products.Five import BrowserView
from zope.component import getMultiAdapter
from zope.component import getUtility


class FolderView(BrowserView):
    def __init__(self, context, request):
        super().__init__(context, request)

        self.plone_view = getMultiAdapter((context, request), name="plone")
        self.portal_state = getMultiAdapter(
            (context, request), name="plone_portal_state"
        )
        self.pas_member = getMultiAdapter((context, request), name="pas_member")

        # A request parameter can be a list or any text: ignore what is not
        # a positive number.
        self.b_size = 20
        for key in ("b_size", "limit_display"):
            b_size = safe_int(getattr(self.request, key, None))
            if b_size > 0:
                self.b_size = b_size
                break
        self.b_start = max(safe_int(getattr(self.request, "b_start", None)), 0)

    def results(self, **kwargs):
        """Return a content listing based result set with contents of the
        folder.

        :param **kwargs: Any keyword argument, which can be used for catalog
                         queries.
        :type  **kwargs: keyword argument

        :returns: plone.app.contentlisting based result set.
        :rtype: ``plone.app.contentlisting.interfaces.IContentListing`` based
                sequence.
        """
        # Extra filter
        kwargs.update(content_filter(self.request))
        if "object_provides" not in kwargs:  # object_provides is more specific
            kwargs.setdefault("portal_type", self.friendly_types)
        kwargs.setdefault("batch", True)
        kwargs.setdefault("b_size", self.b_size)
        kwargs.setdefault("b_start", self.b_start)

        listing = aq_inner(self.context).restrictedTraverse("@@folderListing", None)
        if listing is None:
            return []
        results = listing(**kwargs)
        return results

    def batch(self):
        batch = Batch(self.results(), size=self.b_size, start=self.b_start, orphan=1)
        return batch

    def normalizeString(self, text):
        return self.plone_view.normalizeString(text)

    def toLocalizedTime(self, time, long_format=None, time_only=None):
        return self.plone_view.toLocalizedTime(time, long_format, time_only)

    @property
    def friendly_types(self):
        return self.portal_state.friendly_types()

    @property
    def isAnon(self):
        return self.portal_state.anonymous()

    @property
    def navigation_root_url(self):
        return self.portal_state.navigation_root_url()

    @property
    def use_view_action(self):
        registry = getUtility(IRegistry)
        return registry.get("plone.types_use_view_action_in_listings", [])

    @property
    def show_about(self):
        registry = getUtility(IRegistry)
        settings = registry.forInterface(ISecuritySchema, prefix="plone")
        show_about = getattr(settings, "allow_anon_views_about", False)
        return show_about or not self.isAnon

    @property
    def no_items_message(self):
        return _(
            "description_no_items_in_folder",
            default="There are currently no items in this folder.",
        )
