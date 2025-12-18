from dataclasses import dataclass

from typing import Any


@dataclass
class Validations:

    data: Any

    def analytics(self):

        assert not self.data.empty, "Data don't should be empty"

        assert 'dimension_value' in self.data.columns, "'dimension_value' column is necessary"

        # TODO: change the last assert

        assert self.data.dimension_value.str.len().unique(
        )[0] == 3, "The 'dimension_value' columns should have three elements (sourceMedium, device, campaign)"

    def shopify(self):

        assert 'referring_site' in self.data.columns, "'referring_site' column is necessary"

    def woocommerce(self):

        pass

    def vtex(self):

        pass

    def magento(self):

        pass

    def shop(self):

        pass
