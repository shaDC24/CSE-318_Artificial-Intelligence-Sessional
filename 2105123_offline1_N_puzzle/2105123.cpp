#include <iostream>
#include <vector>
#include <cmath>
#include <queue>
#include <unordered_set>

using namespace std;

class Position
{
public:
    int row, col;
    Position() {}
    Position(int r, int c)
    {
        this->row = r;
        this->col = c;
    }

    Position(const Position &other)
    {
        this->row = other.row;
        this->col = other.col;
    }

    bool operator==(const Position &other) const
    {
        return this->row == other.row && this->col == other.col;
    }
};

class Node
{
private:
    vector<vector<int>> board;
    int boardSize;
    int moves;
    Node *prevNode;
    Position zeroPos;

public:
    Node(vector<vector<int>> &board, int size)
    {
        this->boardSize = size;
        this->moves = 0;
        this->prevNode = NULL;
        this->board = board;

        bool zeroFound = false;

        for (int i = 0; (i < boardSize) && (!zeroFound); i++)
        {
            for (int j = 0; j < boardSize; j++)
            {
                if (board[i][j] == 0)
                {
                    zeroPos = Position(i, j);
                    zeroFound = true;
                }
            }
        }
    }

    vector<vector<int>> getBoard() const
    {
        return this->board;
    }
    int getBoardSize()
    {
        return this->boardSize;
    }
    void setMoves(int move)
    {
        this->moves = move;
    }
    int getMoves()
    {
        return this->moves;
    }
    void setZeroPos(Position &zeroPos)
    {
        this->zeroPos = zeroPos;
    }
    Position getZerosPos()
    {
        return this->zeroPos;
    }
    void setParentNode(Node *prevNode)
    {

        this->prevNode = prevNode;
    }
    Node *getParentNode()
    {
        return prevNode;
    }
    vector<Node *> getAllChild()
    {
        vector<Node *> children;

        int zeroRow = this->zeroPos.row;
        int zeroCol = this->zeroPos.col;

        vector<pair<int, int>> directions = {
            {-1, 0},
            {1, 0},
            {0, -1},
            {0, 1}};

        for (pair<int, int> dir : directions)
        {
            int newRow = zeroRow + dir.first;
            int newCol = zeroCol + dir.second;

            if (newRow >= 0 && newRow < boardSize && newCol >= 0 && newCol < boardSize)
            {
                vector<vector<int>> newBoardState = this->board;
                swap(newBoardState[zeroRow][zeroCol], newBoardState[newRow][newCol]);

                Node *newChildState = new Node(newBoardState, boardSize);

                newChildState->setMoves(this->moves + 1);
                Position newPos(newRow, newCol);
                newChildState->setZeroPos(newPos);
                newChildState->setParentNode(this);
                children.push_back(newChildState);
            }
        }
        return children;
    }

    Node *CurrentNode()
    {
        return this;
    }

    bool isCurGoalState()
    {
        for (int i = 0; i < boardSize; ++i)
        {
            for (int j = 0; j < boardSize; ++j)
            {
                if (i == boardSize - 1 && j == boardSize - 1)
                {
                    if (this->board[i][j] != 0)
                    {
                        return false;
                    }
                }
                else
                {
                    if (this->board[i][j] != (i * boardSize + j + 1))
                    {
                        return false;
                    }
                }
            }
        }

        return true;
    }
    bool isEqualState(const Node *node) const
    {
        for (int i = 0; i < boardSize; i++)
        {
            for (int j = 0; j < boardSize; j++)
            {
                if (this->board[i][j] != node->board[i][j])
                {
                    return false;
                }
            }
        }
        return true;
    }
    void printCurrentBoardState()
    {
        for (int i = 0; i < boardSize; i++)
        {
            for (int j = 0; j < boardSize; j++)
            {
                cout << this->board[i][j] << " ";
            }
            cout << endl;
        }
        cout << endl;
    }

    ~Node()
    {
    }

    bool operator==(const Node &other) const
    {
        return this->board == other.board;
    }
    Node &operator=(const Node &other)
    {
        if (this != &other)
        {
            this->board = other.board;
            this->boardSize = other.boardSize;
            this->moves = other.moves;
            this->zeroPos = other.zeroPos;
            this->prevNode = other.prevNode;
        }
        return *this;
    }
};

enum HeuristicType
{
    HAMMING = 1,
    MANHATTAN = 2,
    EUCLIDEAN = 3,
    LINEAR_CONFLICT = 4
};

class HeuristicFunctions
{

private:
    int hammingDistance(Node *node)
    {
        int distance = 0;
        int n = node->getBoardSize();
        vector<vector<int>> board = node->getBoard();

        for (int i = 0; i < n; i++)
        {
            for (int j = 0; j < n; j++)
            {
                int expectedValue = i * n + j + 1;
                if (i == n - 1 && j == n - 1)
                    expectedValue = 0;

                if (board[i][j] != 0 && board[i][j] != expectedValue)
                {
                    distance++;
                }
            }
        }
        // cout << "Distance : " << distance << endl;
        return distance;
    }

    int manhattanDistance(Node *node)
    {
        int distance = 0;
        int n = node->getBoardSize();
        auto board = node->getBoard();

        for (int i = 0; i < n; i++)
        {
            for (int j = 0; j < n; j++)
            {
                int value = board[i][j];

                if (value != 0)
                {
                    int goalRow = (value - 1) / n;
                    int goalCol = (value - 1) % n;
                    distance += (abs(i - goalRow) + abs(j - goalCol));
                }
            }
        }
        // cout << "Distance : " << distance << endl;
        return distance;
    }

    int euclideanDistance(Node *node)
    {
        double dist = 0.0;
        int n = node->getBoardSize();
        auto board = node->getBoard();

        for (int i = 0; i < n; i++)
        {
            for (int j = 0; j < n; j++)
            {
                int value = board[i][j];
                if (value != 0)
                {
                    int goalRow = (value - 1) / n;
                    int goalCol = (value - 1) % n;
                    dist += sqrt((i - goalRow) * (i - goalRow) + (j - goalCol) * (j - goalCol));
                }
            }
        }
        int distance = static_cast<int>(round(dist));
        // cout << "Distance : " << distance << endl;
        return distance;
    }

    int linearConflict(Node *node)
    {
        int n = node->getBoardSize();
        auto board = node->getBoard();
        int manhattanDist = manhattanDistance(node);
        int linearConflicts = 0;

        for (int row = 0; row < n; row++)
        {
            for (int i = 0; i < n - 1; i++)
            {
                for (int j = i + 1; j < n; j++)
                {
                    int cell1 = board[row][i];
                    int cell2 = board[row][j];

                    if ((cell1 != 0) && (cell2 != 0) && ((cell1 - 1) / n == row) && ((cell2 - 1) / n == row) && (cell1 > cell2))
                    {
                        linearConflicts++;
                    }
                }
            }
        }

        for (int col = 0; col < n; col++)
        {
            for (int i = 0; i < n - 1; i++)
            {
                for (int j = i + 1; j < n; j++)
                {
                    int cell1 = board[i][col];
                    int cell2 = board[j][col];

                    if ((cell1 != 0) && (cell2 != 0) && ((cell1 - 1) % n == col) && ((cell2 - 1) % n == col) && (cell1 > cell2))
                    {
                        linearConflicts++;
                    }
                }
            }
        }
        int distance = (manhattanDist + 2 * linearConflicts);
        // cout << "Distance : " << distance << endl;
        return distance;
    }

public:
    // h(n)
    int calculateHeuristic(Node *node, HeuristicType type)
    {
        if (!node || node->getBoard().empty())

        {
            return 0;
        }
        switch (type)
        {
        case HAMMING:
            return hammingDistance(node);
        case MANHATTAN:
            return manhattanDistance(node);
        case EUCLIDEAN:
            return euclideanDistance(node);
        case LINEAR_CONFLICT:
            return linearConflict(node);
        default:
            return 0;
        }
    }
    // f(n)
    int distanceWithMoves_fn(Node *node, HeuristicType type)
    {
        return (calculateHeuristic(node, type) + node->getMoves());
    }

    string getHeuristicName(HeuristicType type)
    {
        switch (type)
        {
        case HAMMING:
            return "HAMMING";
        case MANHATTAN:
            return "MANHATTAN";
        case EUCLIDEAN:
            return "EUCLIDEAN";
        case LINEAR_CONFLICT:
            return "LINEAR_CONFLICT";
        default:
            return "UNKNOWN";
        }
    }
};

class N_Puzzle
{
private:
    int size;
    HeuristicType type;
    HeuristicFunctions heurFunc;
    struct CompareNodes
    {
        HeuristicFunctions heuristic;
        HeuristicType type;

        CompareNodes(HeuristicType t) : type(t) {}

        bool operator()(Node *anode, Node *bnode)
        {
            int fa = heuristic.distanceWithMoves_fn(anode, type);
            int fb = heuristic.distanceWithMoves_fn(bnode, type);

            if (fa == fb)
            {
                int ga = anode->getMoves();
                int gb = bnode->getMoves();

                if (ga == gb)
                {
                    int ha = heuristic.calculateHeuristic(anode, type);
                    int hb = heuristic.calculateHeuristic(bnode, type);

                    return ha < hb;
                }
                else
                {
                    return ga < gb;
                }
            }
            return fa > fb;
        }
    };

    struct NodeHash
    {

        size_t operator()(const Node *node) const
        {
            vector<vector<int>> board = node->getBoard();
            int size = board.size();
            size_t hashValue = 0;
            const int base = 31;

            for (int i = 0; i < size; i++)
            {
                for (int j = 0; j < size; j++)
                {
                    hashValue = hashValue * base + board[i][j];
                }
            }

            return hashValue;
        }
    };

    struct NodeEqual
    {
        bool operator()(const Node *anode, const Node *bnode) const
        {
            return anode->isEqualState(bnode);
        }
    };

    int inversionsRowMajoring(Node *node)
    {
        int inversions = 0;
        vector<int> FlatArray(size * size);

        int index = 0;
        vector<vector<int>> board = node->getBoard();

        for (int i = 0; i < size; i++)
        {
            for (int j = 0; j < size; j++)
            {
                FlatArray[index] = board[i][j];
                index += 1;
            }
        }
        for (int i = 0; i < size * size; i++)
        {
            for (int j = i + 1; j < size * size; j++)
            {
                if ((FlatArray[i] != 0) && (FlatArray[j] != 0) && (FlatArray[i] > FlatArray[j]))
                {
                    inversions++;
                }
            }
        }

        return inversions;
    }

    bool isSolvable(Node *node)
    {
        int inversions = inversionsRowMajoring(node);
        vector<vector<int>> board = node->getBoard();

        int zeroRow = node->getZerosPos().row;

        int rowFromBottom = size - zeroRow;

        if (size % 2 == 1)
        {

            // cout << "Size : " << size << " Inversion : " << inversions << endl;
            return inversions % 2 == 0;
        }
        else
        {

            // cout << "Size : " << size << " Inversion : " << inversions << " Row from bottom : " << rowFromBottom << endl;
            return ((rowFromBottom % 2 == 0) && (inversions % 2 != 0)) || ((rowFromBottom % 2 != 0) && (inversions % 2 == 0));
        }
    }

    void printPath(Node *node)
    {
        if (node == NULL)
            return;

        printPath(node->getParentNode());
        node->printCurrentBoardState();
        cout << endl;
    }
    void printTask(Node *node, int expandnodes, int explorednodes)
    {
        cout << "Minimum number of moves: " << node->getMoves() << endl;
        cout << endl;
        cout << "Steps: " << endl;
        cout << endl;
        printPath(node);
        cout << endl;

        cout << "Number of nodes explored: " << explorednodes << endl;
        cout << "Number of nodes expanded: " << expandnodes << endl;

        cout << endl;
    }

public:
    N_Puzzle(int size)
    {
        this->size = size;
    }
    void setHeuristicType(HeuristicType type)
    {
        this->type = type;
    }

    void solvingPuzzle(vector<vector<int>> &puzzle)
    {

        CompareNodes compareNodes(type);

        priority_queue<Node *, vector<Node *>, CompareNodes> openList(compareNodes);
        unordered_set<Node *, NodeHash, NodeEqual> closedSet;

        cout << "### Solving with " << heurFunc.getHeuristicName(type) << " heuristic function ### " << endl;

        Node *startNode = new Node(puzzle, this->size);

        if (!isSolvable(startNode))
        {
            cout << "Unsolvable puzzle" << endl;
            return;
        }
        else
        {
            int expandNodes = 0;
            int exploredNodes = 0;

            openList.push(startNode);
            exploredNodes++;

            while (!openList.empty())
            {
                Node *node = openList.top();
                openList.pop();

                if (node->isCurGoalState())
                {
                    printTask(node, expandNodes, exploredNodes);
                    return;
                }

                vector<Node *> children = node->getAllChild();
                expandNodes++;
                for (int i = 0; i < children.size(); i++)
                {
                    if (closedSet.find(children[i]) == closedSet.end())
                    {
                        openList.push(children[i]);
                        exploredNodes++;
                    }
                }

                closedSet.insert(node);
            }
        }
    }
};

int main()
{
    int boardSize;
    cout << "Input Board size: ";
    cin >> boardSize;

    vector<vector<int>> nPuzzle(boardSize, vector<int>(boardSize));

    cout << "Input the puzzle:" << endl;
    for (int i = 0; i < boardSize; i++)
    {
        for (int j = 0; j < boardSize; j++)
        {
            cin >> nPuzzle[i][j];
        }
    }

    N_Puzzle npuz(boardSize);

    while (true)
    {
        cout << endl;
        cout << "Choose a heuristic function:" << endl;
        cout << "1. Hamming" << endl;
        cout << "2. Euclidean" << endl;
        cout << "3. Manhattan" << endl;
        cout << "4. Linear Conflict" << endl;
        cout << "0. Quit" << endl;

        int choice;
        cout << "Input your choice (0-4): ";
        cin >> choice;

        if (choice == 0)
        {
            cout << "Exiting..." << endl;
            break;
        }

        HeuristicType selectedHeuristic;
        switch (choice)
        {
        case 1:
            selectedHeuristic = HAMMING;
            break;
        case 2:
            selectedHeuristic = EUCLIDEAN;
            break;
        case 3:
            selectedHeuristic = MANHATTAN;
            break;
        case 4:
            selectedHeuristic = LINEAR_CONFLICT;
            break;
        default:
            cout << "Invalid choice. Using default heuristic (Hamming)." << endl;
            selectedHeuristic = HAMMING;
            break;
        }

        npuz.setHeuristicType(selectedHeuristic);
        npuz.solvingPuzzle(nPuzzle);
    }

    return 0;
}
