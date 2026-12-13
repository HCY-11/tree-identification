const imageCanvas = document.getElementById('imageCanvas');
const imageContext = imageCanvas.getContext('2d');

let files = [];
const drawingCanvas = document.getElementById('drawingCanvas');
const drawingContext = drawingCanvas.getContext('2d');
let prevDrawState = drawingContext.getImageData(0, 0, drawingCanvas.width, drawingCanvas.height);
const prevDrawStates = [];

let drawing = false;
let lastX, lastY;
let brushColor = 'black';
let brushSize = 2;
let imageIdx = 0;

// Load image
const imageInput = document.getElementById('fileInput');
imageInput.addEventListener('change', loadImage);

function sortFunc(a, b) {
    let aName = '' + a.name;
    let bName = '' + b.name;

    let aIdx = parseInt(aName.slice(aName.lastIndexOf('_') + 1, aName.lastIndexOf('.')));
    let bIdx = parseInt(bName.slice(bName.lastIndexOf('_') + 1, bName.lastIndexOf('.')));

    return aIdx - bIdx;
}

function loadImage(event) {
    files = Array.from(event.target.files);
    files = files.sort(sortFunc);
    for (let i = 0; i < files.length; i++) {
        prevDrawStates.push([]);
    }

    const file = files[0];
    if (file) {
        while (file.type != 'image/jpeg') {
            imageIdx++;
            file = files[imageIdx];
            if (imageIdx > files.length) {
                console.error('no images found in directory!');
            }
        }
        console.log(file.type);
        console.log(file.name);
        const reader = new FileReader();
        reader.onload = function (e) {
            const image = new Image();
            image.onload = function () {
                imageContext.clearRect(0, 0, imageCanvas.width, imageCanvas.height);
                imageContext.drawImage(image, 0, 0, imageCanvas.width, imageCanvas.height);
            };
            image.src = e.target.result;
        };
        reader.readAsDataURL(file);
    }
}
function prevImage() {
    iterImage(-1);
}

function nextImage() {
    iterImage(+1);
}

function iterImage(inc) {
    if (files.length == 0) {
        return;
    }

    prevDrawStates[imageIdx].push(drawingContext.getImageData(0, 0, drawingCanvas.width, drawingCanvas.height));

    imageIdx = (imageIdx + inc) % files.length;

    if (prevDrawStates[imageIdx].length == 0) {
        drawingContext.clearRect(0, 0, drawingCanvas.width, drawingCanvas.height);
        prevDrawState = drawingContext.getImageData(0, 0, drawingCanvas.width, drawingCanvas.height);
    } else {
        drawingContext.putImageData(prevDrawStates[imageIdx].pop(), 0, 0);
        prevDrawState = prevDrawStates[imageIdx][prevDrawStates.length - 1];
    }

    const file = files[imageIdx];
    if (file) {
        while (file.type != 'image/jpeg') {
            imageIdx = (imageIdx + inc) % files.length;
            file = files[imageIdx];
        }
        const reader = new FileReader();
        reader.onload = function (e) {
            const image = new Image();
            image.onload = function () {
                imageContext.clearRect(0, 0, imageCanvas.width, imageCanvas.height);
                imageContext.drawImage(image, 0, 0, imageCanvas.width, imageCanvas.height);
            };
            image.src = e.target.result;
        };
        reader.readAsDataURL(file);
    }
}

// Drawing events
drawingCanvas.addEventListener('mousedown', startDrawing);
drawingCanvas.addEventListener('mousemove', draw);
drawingCanvas.addEventListener('mouseup', stopDrawing);
drawingCanvas.addEventListener('mouseout', stopDrawing);

// Brush color and size
function changeBrushColor() {
    brushColor = document.getElementById('brushColor').value;
}

function changeBrushSize() {
    brushSize = document.getElementById('brushSize').value;
}

function startDrawing(event) {
    drawing = true;
    lastX = event.clientX - drawingCanvas.offsetLeft;
    lastY = event.clientY - drawingCanvas.offsetTop;

    console.log('startDrawing');
}

function draw(event) {
    if (!drawing) return;

    const currentX = event.clientX - drawingCanvas.offsetLeft;
    const currentY = event.clientY - drawingCanvas.offsetTop;

    drawingContext.beginPath();
    drawingContext.moveTo(lastX, lastY);
    drawingContext.lineTo(currentX, currentY);
    drawingContext.lineWidth = brushSize;
    drawingContext.strokeStyle = brushColor;
    drawingContext.stroke();

    if (currentX < 0 || currentX > drawingCanvas.width - 1 ||
        currentY < 0 || currentY > drawingCanvas.height - 1) {
        drawing = false;
        console.log('drawingStopped');
        return;
    }

    lastX = currentX;
    lastY = currentY;
}

function undo() {
    if (prevDrawStates[imageIdx].length > 0) {
        drawingContext.putImageData(prevDrawStates[imageIdx].pop(), 0, 0);
        if (prevDrawStates[imageIdx].length == 0) {
            prevDrawState = drawingContext.getImageData(0, 0, drawingCanvas.width, drawingCanvas.height);
        } else {
            prevDrawState = prevDrawStates[imageIdx][prevDrawStates.length - 1];
        }
    }
}

function stopDrawing() {
    drawing = false;

    prevDrawStates[imageIdx].push(prevDrawState);
    prevDrawState = drawingContext.getImageData(0, 0, drawingCanvas.width, drawingCanvas.height);
    console.log('stopDrawing');
}

// Export drawing
function exportTrimap() {
    exportDrawing("gray", "trimap");
}

function exportSegmentation() {
    exportDrawing("white", "coarse");
}

function exportDrawing(fillStyle, name_extension) {
    if (files.length == 0) {
        return;
    }

    // Create a canvas to export the drawing
    const exportCanvas = document.createElement('canvas');
    exportCanvas.width = drawingCanvas.width;
    exportCanvas.height = drawingCanvas.height;
    const exportContext = exportCanvas.getContext('2d');
    exportContext.fillStyle = fillStyle;

    // Draw the drawing on the export canvas
    exportContext.fillRect(0, 0, exportCanvas.width, exportCanvas.height);
    exportContext.drawImage(drawingCanvas, 0, 0);

    // Export the export canvas as an image
    const drawingDataUrl = exportCanvas.toDataURL('image/png');
    const link = document.createElement('a');
    link.href = drawingDataUrl;
    const file = files[imageIdx];
    let fileName = '';
    if (file) {
        fileName = file.name;
    }
    link.download = fileName.slice(0, fileName.length - 4) + '_' + name_extension + '.png';
    link.click();
}

function startFillListener() {
    document.addEventListener('click', fill);
}

// Fill tool
function fill(event) {
    const x = event.clientX - drawingCanvas.offsetLeft;
    const y = event.clientY - drawingCanvas.offsetTop;

    if (x < 0 || x > drawingCanvas.width - 1 ||
        y < 0 || y > drawingCanvas.height - 1) {
        console.log(x, y);
        document.removeEventListener('click', fill);
        document.addEventListener('click', fill);
        return;
    }

    // Get the pixel color at the starting point
    const pixelColor = brushColor == 'white' ? 0xFFFFFFFF : 0xFF000000;

    // Perform flood fill
    floodFill(drawingContext, x, y, pixelColor);

    document.removeEventListener('click', fill);
}

function getPixel(pixelData, x, y) {
    if (x < 0 || y < 0 || x >= pixelData.width || y >= pixelData.height) {
        return -1;  // impossible color
    } else {
        return pixelData.data[y * pixelData.width + x];
    }
}

function floodFill(ctx, x, y, fillColor) {
    // read the pixels in the canvas
    const imageData = ctx.getImageData(0, 0, ctx.canvas.width, ctx.canvas.height);

    // make a Uint32Array view on the pixels so we can manipulate pixels
    // one 32bit value at a time instead of as 4 bytes per pixel
    const pixelData = {
        width: imageData.width,
        height: imageData.height,
        data: new Uint32Array(imageData.data.buffer),
    };

    // get the color we're filling
    const targetColor = getPixel(pixelData, x, y);

    // check we are actually filling a different color
    if (targetColor !== fillColor) {
        const spansToCheck = [];

        function addSpan(left, right, y, direction) {
            spansToCheck.push({ left, right, y, direction });
        }

        function checkSpan(left, right, y, direction) {
            let inSpan = false;
            let start;
            let x;
            for (x = left; x < right; ++x) {
                const color = getPixel(pixelData, x, y);
                if (color === targetColor) {
                    if (!inSpan) {
                        inSpan = true;
                        start = x;
                    }
                } else {
                    if (inSpan) {
                        inSpan = false;
                        addSpan(start, x - 1, y, direction);
                    }
                }
            }
            if (inSpan) {
                inSpan = false;
                addSpan(start, x - 1, y, direction);
            }
        }

        addSpan(x, x, y, 0);

        while (spansToCheck.length > 0) {
            const { left, right, y, direction } = spansToCheck.pop();

            // do left until we hit something, while we do this check above and below and add
            let l = left;
            while (true) {
                --l;
                const color = getPixel(pixelData, l, y);
                if (color !== targetColor) {
                    break;
                }
            }
            ++l;

            let r = right;
            while (true) {
                ++r;
                const color = getPixel(pixelData, r, y);
                if (color !== targetColor) {
                    break;
                }
            }

            const lineOffset = y * pixelData.width;
            pixelData.data.fill(fillColor, lineOffset + l, lineOffset + r);

            if (direction <= 0) {
                checkSpan(l, r, y - 1, -1);
            } else {
                checkSpan(l, left, y - 1, -1);
                checkSpan(right, r, y - 1, -1);
            }

            if (direction >= 0) {
                checkSpan(l, r, y + 1, +1);
            } else {
                checkSpan(l, left, y + 1, +1);
                checkSpan(right, r, y + 1, +1);
            }
        }

        // put the data back
        ctx.putImageData(imageData, 0, 0);
    }
}
