import { createCn } from "cn/config"

/**
 * Class merging that knows the Figma text styles from globals.css. Without
 * this, `text-body` or `text-caption` would be taken for colors and dropped
 * next to `text-foreground`.
 */
export const cn = createCn({
  extend: {
    classGroups: {
      "font-size": [
        {
          text: [
            "display",
            "title-page",
            "title-section",
            "title-brand",
            "body",
            "body-small",
            "caption",
          ],
        },
      ],
    },
  },
})
