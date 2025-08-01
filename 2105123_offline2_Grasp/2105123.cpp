#include <iostream>
#include <iomanip>
#include <fstream>
#include <algorithm>
#include <climits>
#include <time.h>
#include <random>
#include <vector>
#include <map>

using namespace std;

#define ll long long
#define vvpill vector<vector<pair<int, ll>>>
#define vpill vector<pair<int, ll>>
#define pill pair<int, ll>
#define pecll pair<EDGE_CLASS, ll>
map<string, int> knownBestSolutions = {
    {"G1", 12078},
    {"G2", 12084},
    {"G3", 12077},
    {"G11", 627},
    {"G12", 621},
    {"G13", 645},
    {"G14", 3187},
    {"G15", 3169},
    {"G16", 3172},
    {"G22", 14123},
    {"G23", 14129},
    {"G24", 14131},
    {"G32", 1560},
    {"G33", 1537},
    {"G34", 1541},
    {"G35", 8000},
    {"G36", 7996},
    {"G37", 8009},
    {"G43", 7027},
    {"G44", 7022},
    {"G45", 7020},
    {"G48", 6000},
    {"G49", 6000},
    {"G50", 5988}};

class ANSWER_CLASS
{
public:
    string Name = "";
    int n = 0;
    int m = 0;
    int simple_randomized = 0;
    int simple_greedy = 0;
    int semi_greedy = 0;
    int simple_local_iterations = 0;
    int simple_local_average_value = 0;
    int grasp_iterations = 0;
    int best_value = 0;
    int known_best_solution = 0;
    int k = 0;
    ofstream outFile1;
    ANSWER_CLASS() {}

    void initializeCSV(const string &filename)
    {
        cout << "Initializing csv" << endl;
        outFile1.open(filename, ios::app);

        outFile1 << "Problem,        ,        ,Constructive algorithm           ,                         ,                  ,Local search                        , ,             ,GRASP            ,             ,Known best solution or upper bound\n";
        outFile1 << "Name   ,[V] or n,[E] or m,Simple Randomized or Randomized-1,Simple Greedy or Greedy-1,Semi-greedy-1     ,Simple local or local-1(Semi-greedy), ,             ,GRASP-1          ,             ,                                  \n";
        outFile1 << "       ,        ,        ,                                 ,                         ,                  , No. of iterations                  ,k,Average value ,No. of iterations,Best value    ,                                  \n";
        outFile1.close();
    }
    bool existsInCSV(const string &filename)
    {
        ifstream inFile(filename);
        string line;
        while (getline(inFile, line))
        {
            if (line.rfind(Name + ",", 0) == 0)

            {
                return true;
            }
        }
        return false;
    }

    void write_to_csv(const string &filename)
    {
        cout << Name << " is Writing in the csv" << endl;

        outFile1.open(filename, ios::app);
        auto it = knownBestSolutions.find(Name);
        if (it != knownBestSolutions.end())
        {
            known_best_solution = it->second;
        }
        else
        {
            known_best_solution = -1;
        }

        outFile1 << left << setw(10) << Name << ","
                 << setw(10) << n << ","
                 << setw(8) << m << ","
                 << setw(30) << simple_randomized << ","
                 << setw(25) << simple_greedy << ","
                 << setw(15) << semi_greedy << ","
                 << setw(30) << simple_local_iterations << ","
                 << setw(30) << k << ","
                 << setw(20) << simple_local_average_value << ","
                 << setw(15) << grasp_iterations << ","
                 << setw(12) << best_value << ",";

        if (known_best_solution != -1)
            outFile1 << setw(25) << known_best_solution << "\n";
        else
            outFile1 << setw(25) << "N/A" << "\n";

        outFile1.close();
    }
};
class EDGE_CLASS
{
    int from, to;
    ll weight;

public:
    EDGE_CLASS() {}
    EDGE_CLASS(int f, int t, ll w)
    {
        this->from = f;
        this->to = t;
        this->weight = w;
    }

    EDGE_CLASS(const EDGE_CLASS &other)
    {
        this->from = other.from;
        this->to = other.to;
        this->weight = other.weight;
    }

    int getFrom() { return from; }
    int getTo() { return to; }
    ll getWeight() { return weight; }
};

class GRAPH_CLASS
{
private:
    int vertices_n;
    int edges_m;
    vector<EDGE_CLASS> edges;
    vvpill adjecentNeighbours;

public:
    GRAPH_CLASS() {}
    GRAPH_CLASS(int vertices, int edges, vector<EDGE_CLASS> &inputedges)
    {
        // cout << "Graph class initialization" << endl;
        this->vertices_n = vertices;
        this->edges_m = edges;
        this->edges = inputedges;
        this->adjecentNeighbours.resize(this->vertices_n + 1, vpill());
        for (EDGE_CLASS &edge : this->edges)
        {
            int u = edge.getFrom();
            int v = edge.getTo();
            ll w = edge.getWeight();
            adjecentNeighbours[u].push_back({v, w});
            adjecentNeighbours[v].push_back({u, w});
        }
    }
    GRAPH_CLASS(const GRAPH_CLASS &other)
    {
        this->vertices_n = other.vertices_n;
        this->edges_m = other.edges_m;
        this->edges = other.edges;
        this->adjecentNeighbours = other.adjecentNeighbours;
    }
    int getVertexCount() { return vertices_n; }
    int getEdgeCount() { return edges_m; }
    vector<EDGE_CLASS> &getEdges() { return edges; }
    vvpill getAdjacencyList() { return adjecentNeighbours; }
    /*pecll getMinWeightedEdge()
    {
        EDGE_CLASS minedge;
        ll minwt = LLONG_MAX;
        for (EDGE_CLASS &edge : this->edges)
        {
            if (edge.getWeight() < minwt)
            {
                minwt = edge.getWeight();
                minedge = edge;
            }
        }
        return {minedge, minwt};
    }
    pecll getMaxWeightedEdge()
    {
        EDGE_CLASS maxedge;
        ll maxwt = LLONG_MIN;
        for (EDGE_CLASS &edge : this->edges)
        {
            if (edge.getWeight() > maxwt)
            {
                maxwt = edge.getWeight();
                maxedge = edge;
            }
        }
        return {maxedge, maxwt};
    }*/
};

// X=0,Y=1
class ALGORITHM_CLASS
{
    GRAPH_CLASS graph;

public:
    ALGORITHM_CLASS(GRAPH_CLASS &graph)
    {
        // cout << "In the algorithm class" << endl;
        this->graph = graph;
    }
    ll getCutWeight(vector<int> &partitionVector)
    {
        ll value = 0;
        for (EDGE_CLASS edg : graph.getEdges())
        {
            if (partitionVector[edg.getFrom()] != partitionVector[edg.getTo()])
            {
                value += edg.getWeight();
            }
        }
        return value;
    }
    /*ll getModifiedCutWeight(vector<int> &partitionVector, int vertex, ll cutvalue)
    {
        ll value = cutvalue;
        vvpill adjlist = graph.getAdjacencyList();
        for (pill &node : adjlist[vertex])
        {
            int v = node.first;
            ll wt = node.second;

            if (partitionVector[vertex] == partitionVector[v])
            {
                value = value - wt;
            }
            else
            {
                value = value + wt;
            }
        }
        return value;
    }*/
    ll RANDOMIZED(int iterations)
    {
        // cout << "In the randomized Function" << endl;
        random_device rd;
        mt19937 rng(rd());
        uniform_real_distribution<> dist(0.0, 1.0);
        if (iterations == 0)
            return 0;

        ll sum_cut_weight = 0;
        int vertices = graph.getVertexCount();
        for (int i = 0; i < iterations; i++)
        {
            vector<int> partitionVector(vertices + 1, -1);
            for (int vrtx = 1; vrtx <= vertices; vrtx++)
            {
                partitionVector[vrtx] = (dist(rng) >= 0.5) ? 0 : 1;
            }
            ll cutweight = getCutWeight(partitionVector);
            sum_cut_weight += cutweight;
        }

        // cout << "Average randomized cut " << (sum_cut_weight / iterations) << endl;
        return (sum_cut_weight / iterations);
    }
    ll GREEDY()
    {
        // cout << "In the greedy Function" << endl;
        ll cutwt = 0;
        EDGE_CLASS maximum_edge;
        ll maxwt = LLONG_MIN;
        for (EDGE_CLASS &edg : graph.getEdges())
        {
            if (edg.getWeight() > maxwt)
            {
                maxwt = edg.getWeight();
                maximum_edge = edg;
            }
        }

        if (maxwt == LLONG_MIN)
        {
            cout << "There we got no maximum weighted edge" << endl;
            cutwt = 0;
            return 0;
        }

        int vertices = graph.getVertexCount();
        vector<int> partitionVector(vertices + 1, -1);
        partitionVector[maximum_edge.getFrom()] = 0;
        partitionVector[maximum_edge.getTo()] = 1;

        for (int vrtx = 1; vrtx <= vertices; vrtx++)
        {
            if (partitionVector[vrtx] != -1)
                continue;
            ll wx = 0, wy = 0;
            vvpill adjlist = graph.getAdjacencyList();
            for (pill &node : adjlist[vrtx])
            {
                int v = node.first;
                ll wt = node.second;
                if (partitionVector[v] == 0)
                {
                    wy += wt;
                }
                else if (partitionVector[v] == 1)
                {
                    wx += wt;
                }
            }
            if (wx > wy)
                partitionVector[vrtx] = 0;
            else
                partitionVector[vrtx] = 1;
        }
        cutwt = getCutWeight(partitionVector);

        // cout << "Greedy Max Cut " << cutwt << endl;
        return cutwt;
    }
    pair<ll, vector<int>> SEMIGREEDY(double alpha)
    {
        // cout << "In the semi greedy function " << endl;
        srand(time(0));
        int vertices = graph.getVertexCount();
        vector<EDGE_CLASS> edges = graph.getEdges();
        vvpill adjList = graph.getAdjacencyList();
        ll cutValue = 0;

        vector<int> partitionVector(vertices + 1, -1);

        EDGE_CLASS maxEdge;
        ll maxWeight = LLONG_MIN;
        for (EDGE_CLASS &edg : edges)
        {
            if (edg.getWeight() > maxWeight)
            {
                maxWeight = edg.getWeight();
                maxEdge = edg;
            }
        }

        if (maxWeight == LLONG_MIN)
        {
            cout << "  No edges found. Cut weight = 0\n";
            cutValue = 0;
            return {cutValue, vector<int>()};
        }

        partitionVector[maxEdge.getFrom()] = 0;
        partitionVector[maxEdge.getTo()] = 1;

        int count = 2;

        while (count < vertices)
        {
            vector<int> candidatesVERTICES;
            vector<ll> sigmaX(vertices + 1, 0);
            vector<ll> sigmaY(vertices + 1, 0);
            vector<ll> greedyvalues(vertices + 1, 0);

            ll wMin = LLONG_MAX;
            ll wMax = LLONG_MIN;

            for (int v = 1; v <= vertices; v++)
            {
                if (partitionVector[v] != -1)
                    continue;

                for (auto &nbr : adjList[v])
                {
                    int u = nbr.first;
                    ll w = nbr.second;

                    if (partitionVector[u] == 0)
                        sigmaX[v] += w;
                    else if (partitionVector[u] == 1)
                        sigmaY[v] += w;
                }

                greedyvalues[v] = max(sigmaX[v], sigmaY[v]);
                wMin = min(wMin, greedyvalues[v]);
                wMax = max(wMax, greedyvalues[v]);
            }

            if (wMin > wMax)
                break;

            double mu = wMin + alpha * (wMax - wMin);
            for (int v = 1; v <= vertices; v++)
            {
                if (partitionVector[v] == -1 && greedyvalues[v] >= mu)
                {
                    candidatesVERTICES.push_back(v);
                }
            }

            if (candidatesVERTICES.empty())
            {
                cout << "No candidatesVERTICES found, exiting loop early.\n";
                break;
            }

            int randIndex = rand() % candidatesVERTICES.size();
            int selected = candidatesVERTICES[randIndex];

            if (sigmaX[selected] > sigmaY[selected])
                partitionVector[selected] = 1;
            else
                partitionVector[selected] = 0;

            count++;
        }

        cutValue = getCutWeight(partitionVector);
        // cout << "Semi greedy Cut Weight: " << cutValue << endl;

        return {cutValue, partitionVector};
    }
    pair<ll, int> LOCAL_SEARCH_UTIL(vector<int> &partitionVector)
    {
        // cout << "In the optimized local search util" << endl;
        int vertices = graph.getVertexCount();
        int iterations = 0;
        ll cutvalue = getCutWeight(partitionVector);
        vvpill adjList = graph.getAdjacencyList();

        bool improved;
        do
        {
            improved = false;
            vector<int> vertexOrder(vertices);
            for (int i = 0; i < vertices; i++)
                vertexOrder[i] = i + 1;

            random_device rd;
            mt19937 g(rd());
            shuffle(vertexOrder.begin(), vertexOrder.end(), g);

            // random_shuffle(vertexOrder.begin(), vertexOrder.end());

            for (int vrtx : vertexOrder)
            {

                ll delta = 0;
                for (auto &nbr : adjList[vrtx])
                {
                    int v = nbr.first;
                    ll wt = nbr.second;
                    if (partitionVector[vrtx] == partitionVector[v])
                    {
                        delta += wt;
                    }
                    else
                    {
                        delta -= wt;
                    }
                }

                if (delta > 0)
                {
                    partitionVector[vrtx] ^= 1;
                    cutvalue += delta;
                    improved = true;
                    iterations++;
                    break;
                }
            }
        } while (improved);

        return {cutvalue, iterations};
    }
    ll GRASP(int iterations, double alpha = 0.7)
    {
        // cout << "In the grasp class" << endl;
        ll bestCutValue = LLONG_MIN;
        for (int i = 0; i < iterations; i++)
        {
            pair<ll, vector<int>> semigreedyParams = SEMIGREEDY(alpha);
            pair<ll, int> lsparams = LOCAL_SEARCH_UTIL(semigreedyParams.second);
            ll currcut = lsparams.first;
            if (i == 0 || currcut > bestCutValue)
            {
                bestCutValue = currcut;
            }
        }
        // cout << "Best Value From GRASP " << bestCutValue << endl;
        return bestCutValue;
    }
    vector<int> generateInitialSolution(int vertexCount)
    {
        // cout << "Randomly select initial solution for local search" << endl;
        vector<int> partition(vertexCount + 1);
        for (int i = 1; i <= vertexCount; ++i)
        {
            partition[i] = rand() % 2;
        }
        return partition;
    }
    pair<int, ll> evaluateLocalSearchPerformance(int numRuns)
    {
        // cout << "In the evaluateLocalSearchPerformance class" << endl;
        int vertexCount = graph.getVertexCount();
        vector<ll> cutValues;
        vector<int> iterationCounts;

        ll totalCut = 0;
        int totalIterations = 0;

        for (int run = 0; run < numRuns; ++run)
        {
            vector<int> initialSolution = generateInitialSolution(vertexCount);
            pair<ll, int> result = LOCAL_SEARCH_UTIL(initialSolution);

            ll cut = result.first;
            int iterations = result.second;

            cutValues.push_back(cut);
            iterationCounts.push_back(iterations);

            totalCut += cut;
            totalIterations += iterations;
        }

        double avgCut = (double)totalCut / numRuns;
        double avgIterations = (double)totalIterations / numRuns;
        // cout << "Local search avgcut " << avgCut << "avgIterations " << avgIterations << endl;
        return {avgIterations, avgCut};
    }
};

void readGraph(string s, ANSWER_CLASS &ans)
{

    cout << ans.Name << " is now start to work" << endl;

    ifstream fin(s);
    vector<EDGE_CLASS> edges;
    int n, m;
    fin >> n >> m;
    for (int i = 0; i < m; i++)
    {

        int u, v, wt;
        fin >> u >> v >> wt;
        // cout << u << v << wt;
        EDGE_CLASS edg(u, v, wt);
        edges.push_back(edg);
    }

    ans.n = n;
    ans.m = m;
    ans.k = 2;
    int iterations = 2;
    double alpha = 0.5;
    GRAPH_CLASS graph(n, m, edges);
    fin.close();
    ALGORITHM_CLASS algo(graph);
    ans.simple_randomized = algo.RANDOMIZED(iterations);
    ans.simple_greedy = algo.GREEDY();
    ans.best_value = algo.GRASP(iterations, alpha);
    ans.semi_greedy = algo.SEMIGREEDY(alpha).first;
    pair<int, ll> ls = algo.evaluateLocalSearchPerformance(ans.k);
    ans.grasp_iterations = iterations;
    ans.simple_local_average_value = ls.second;
    ans.simple_local_iterations = ls.first;
    string filename = "2105123_iter_2.csv";
    ifstream check(filename);
    if (!check.good())
    {

        ans.initializeCSV(filename);
    }
    check.close();

    ans.write_to_csv(filename);
}
void GRAPH_INVOKING()
{

    for (int i = 1; i <= 54; i++)
    {
        ANSWER_CLASS ans;
        ans.Name = "G" + to_string(i);
        string s = "graph_GRASP/graph_GRASP/set1/g" + to_string(i) + ".rud";
        readGraph(s, ans);
    }
}
void run_selected_algorithm_on_graph(const string &graphPath, const string &algoName, int iterations = 100, double alpha = 0.7)
{
    ifstream fin(graphPath);
    if (!fin)
    {
        cerr << "Error: Could not open graph file " << graphPath << endl;
        return;
    }

    int n, m;
    fin >> n >> m;
    vector<EDGE_CLASS> edges;
    for (int i = 0; i < m; ++i)
    {
        int u, v, w;
        fin >> u >> v >> w;
        edges.emplace_back(u, v, w);
    }
    fin.close();

    GRAPH_CLASS graph(n, m, edges);
    ALGORITHM_CLASS algo(graph);

    cout << "\nRunning " << algoName << " on graph: " << graphPath << endl;

    if (algoName == "randomized")
    {
        ll result = algo.RANDOMIZED(iterations);
        cout << "Randomized average cut weight: " << result << endl;
    }
    else if (algoName == "greedy")
    {
        ll result = algo.GREEDY();
        cout << "Greedy cut weight: " << result << endl;
    }
    else if (algoName == "semi-greedy")
    {
        auto result = algo.SEMIGREEDY(alpha);
        cout << "Semi-greedy cut weight: " << result.first << endl;
    }
    else if (algoName == "local-search")
    {
        auto result = algo.evaluateLocalSearchPerformance(20);
        cout << "Local Search average cut weight: " << result.second
             << ", Average iterations: " << result.first << endl;
    }
    else if (algoName == "grasp")
    {
        ll result = algo.GRASP(iterations, alpha);
        cout << "GRASP best cut weight: " << result << endl;
    }
    else
    {
        cout << "Unknown algorithm: " << algoName << endl;
        cout << "Available options: randomized, greedy, semi-greedy, local-search, grasp" << endl;
    }
}

int main()
{
    srand(time(0));

   GRAPH_INVOKING();
    /*string graphPath, algoName;
    cout << "Enter path to the graph file (e.g., graph_GRASP/set1/g2.rud): ";
    getline(cin, graphPath);

    cout << "Enter algorithm to run (randomized, greedy, semi-greedy, local-search, grasp): ";
    getline(cin, algoName);

    run_selected_algorithm_on_graph(graphPath, algoName);*/

    return 0;
}
