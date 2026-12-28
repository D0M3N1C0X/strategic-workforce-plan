// The tool's Word documents, in its own colours. How a document is written is in design/docx.js, shared by all the tools.
import { word } from "./design/docx.js";

export const { writeDocx, toHtml } = word({ ink: "5A4300", soft: "66614F", line: "D8D2C0", fill: "FBF1D3" });
